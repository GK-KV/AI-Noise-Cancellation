
import torch
import numpy as np
from io import BytesIO
from pydub import AudioSegment
import wave
from df.enhance import enhance
import noisereduce as nr

TARGET_SR = 48000  # DeepFilterNet uses 48kHz

def load_audio_bytes(file_bytes: bytes, target_sr: int = TARGET_SR):
    """Load audio bytes and convert to tensor [1, T] at target_sr."""
    audio_seg = AudioSegment.from_file(BytesIO(file_bytes))
    
    # Convert to mono and target rate
    audio_seg = audio_seg.set_channels(1)
    audio_seg = audio_seg.set_frame_rate(target_sr)
    
    # Get samples as float32 in [-1, 1]
    samples = np.array(audio_seg.get_array_of_samples()).astype(np.float32)
    if audio_seg.sample_width == 2: # int16
        samples = samples / 32768.0
    elif audio_seg.sample_width == 4: # int32
        samples = samples / 2147483648.0
    # Create tensor [1, T]
    audio_tensor = torch.from_numpy(samples).float().unsqueeze(0)
    return audio_tensor, target_sr

def enhance_buffer(model_tuple, file_bytes: bytes, pad_seconds: float = 0.0, crossfade_ms: int = 0, aggressiveness: float = 0.5):
    """
    Enhance bytes -> returns (BytesIO(wav), sample_rate).
    Uses DeepFilterNet + Optional Secondary Pass using Noisereduce with configurable aggressiveness.
    """
    model, df_state = model_tuple
    
    # 1. Load and resample
    audio_tensor, _ = load_audio_bytes(file_bytes, TARGET_SR)
    
    # 2. Inference
    device = next(model.parameters()).device
    audio_tensor = audio_tensor.to(device)
    
    # enhance() can take just the model & state for typical usage
    enhanced = enhance(model, df_state, audio_tensor)
    
    # 3. Output processing
    enhanced_cpu = enhanced.cpu().squeeze() # [T]
    enhanced_np = enhanced_cpu.detach().numpy()
    
    # 3.1. Secondary Pass: Spectral Gating (Hybrid Approach)
    # DeepFilterNet is great at non-stationary noise, but sometimes leaves a digital hiss or light stationary noise.
    # We apply a gentle adaptive spectral gate to clean up artifacts/residue.
    try:
        # prop_decrease controls how much noise to remove (0.0 to 1.0)
        # Higher values = more aggressive noise removal but potential artifacts
        if aggressiveness > 0:
            enhanced_np = nr.reduce_noise(y=enhanced_np, sr=TARGET_SR, stationary=False, prop_decrease=aggressiveness)
    except Exception as e:
        print(f"Post-processing warning: {e}")

    # Clip
    enhanced_np = np.clip(enhanced_np, -1.0, 1.0)
    
    # Convert to int16
    enhanced_int16 = (enhanced_np * 32767).astype(np.int16)
    
    # 4. Write to BytesIO
    out_buffer = BytesIO()
    with wave.open(out_buffer, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(TARGET_SR)
        wf.writeframes(enhanced_int16.tobytes())
    out_buffer.seek(0)
    
    return out_buffer, TARGET_SR
