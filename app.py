import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

import streamlit as st
from src.model_loader import load_model
from src.enhancer import enhance_buffer
from io import BytesIO
import base64
from pydub import AudioSegment

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Noise Cancellation",
    page_icon="🎧",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

    /* Global Theme */
    .stApp {
        background-color: #0E1117;
        font-family: 'Outfit', sans-serif;
        color: #FAFAFA;
    }
    
    /* Hide Streamlit Elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display:none;}
    
    /* Hero Title */
    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }
    
    .hero-subtitle {
        font-size: 1.2rem;
        text-align: center;
        color: #A0A0A0;
        font-weight: 300;
        margin-bottom: 3rem;
    }

    /* Card Containers */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 2rem;
        margin-bottom: 1.5rem;
    }

    /* Primary Button */
    .stButton>button {
        width: 100%;
        background: linear-gradient(92.88deg, #455EB5 9.16%, #5643CC 43.89%, #673FD7 64.72%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.2s ease;
        box-shadow: 0 4px 12px rgba(69, 94, 181, 0.3);
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(69, 94, 181, 0.5);
    }
    .stButton>button:active {
        transform: translateY(0);
    }
    
    /* Download Button */
    .stDownloadButton>button {
        width: 100%;
        background: rgba(255, 255, 255, 0.1);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 12px;
    }
    .stDownloadButton>button:hover {
        background: rgba(255, 255, 255, 0.15);
        border-color: rgba(255, 255, 255, 0.3);
        color: #00f2fe;
    }

    /* Uploader */
    .stFileUploader {
        padding: 2rem;
        border: 2px dashed rgba(255,255,255,0.1);
        border-radius: 16px;
        background: rgba(0,0,0,0.2);
        transition: border-color 0.3s;
    }
    .stFileUploader:hover {
        border-color: #4facfe;
    }

</style>
""", unsafe_allow_html=True)

# ---------- SESSION STATE ----------
if "enhanced_audio" not in st.session_state:
    st.session_state.enhanced_audio = None
if "sample_rate" not in st.session_state:
    st.session_state.sample_rate = None
if "last_uploaded_name" not in st.session_state:
    st.session_state.last_uploaded_name = None

# ---------- MODEL LOADING (Stateless) ----------
@st.cache_resource
def get_model():
    return load_model()

model = get_model() # Likely None for noisereduce

# ---------- MAIN UI ----------

# Hero
st.markdown('<div class="hero-title">Noise Cancellation</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Studio-quality noise cancellation, instantly.</div>', unsafe_allow_html=True)

# Main Interaction Area within a centered "Glass" container
with st.container():
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Upload Audio File",
        type=["wav", "mp3", "ogg", "m4a", "flac"],
        label_visibility="collapsed"
    )
    
    if uploaded_file:
        st.markdown("---")
        
        # 0. Preview Upload
        st.markdown("**Original Audio**")
        st.audio(uploaded_file)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 1. Processing Action
        # 1. Processing Action
        st.caption("Adjust noise removal strength (Higher = cleaner but may affect voice quality)")
        aggressiveness = st.slider("Aggressiveness", min_value=0.0, max_value=1.0, value=0.7, step=0.05, help="Controls how aggressively background noise is removed in the secondary pass.")

        if st.button("✨ Enhance Audio", type="primary"):
             with st.spinner("Removing noise..."):
                try:
                    raw_bytes = uploaded_file.read()
                    # We pass 0s for unused params, logic is now internal to enhancer
                    enhanced_io, sr = enhance_buffer(model, raw_bytes, aggressiveness=aggressiveness)
                    
                    st.session_state.enhanced_audio = enhanced_io
                    st.session_state.sample_rate = sr
                    st.session_state.last_uploaded_name = getattr(uploaded_file, "name", "audio")

                except Exception as e:
                    st.error(f"Processing failed: {e}")
                    
        # 2. Results Display
        if st.session_state.enhanced_audio:
            st.markdown("---")
            st.markdown("**Enhanced Audio**")
            st.audio(st.session_state.enhanced_audio)
            
            # Download Logic
            # Format Selection
            c_dl1, c_dl2 = st.columns([1, 2])
            with c_dl1:
                out_format = st.selectbox(
                    "Format", 
                    ["WAV", "MP3", "FLAC"], 
                    label_visibility="collapsed",
                    key="fmt_select"
                )
            
            with c_dl2:
                # Prepare download helper
                @st.cache_data
                def convert_audio(_wav_bytes: bytes, fmt: str):
                    try:
                        audio = AudioSegment.from_file(BytesIO(_wav_bytes), format="wav")
                        out_buffer = BytesIO()
                        audio.export(out_buffer, format=fmt.lower())
                        out_buffer.seek(0)
                        return out_buffer
                    except Exception as e:
                        return None

                final_audio_io = st.session_state.enhanced_audio
                mime_type = "audio/wav"
                
                # Convert if not WAV
                if out_format != "WAV":
                    with st.spinner(f"Converting to {out_format}..."):
                        final_audio_io = convert_audio(st.session_state.enhanced_audio.getvalue(), out_format)
                        mime_type = f"audio/{out_format.lower()}"
                
                if final_audio_io:
                    file_ext = out_format.lower()
                    st.download_button(
                        label=f"⬇️ Download {out_format}",
                        data=final_audio_io,
                        file_name=f"Clean_{st.session_state.last_uploaded_name}.{file_ext}",
                        mime=mime_type,
                        use_container_width=True
                    )
                else:
                    st.error("Conversion failed. Is FFmpeg installed?")

    else:
        # Placeholder or empty state visual
        st.markdown(
            "<div style='text-align:center; color:#555; margin-top:1rem;'>"
            "Supported: MP3, WAV, M4A, FLAC"
            "</div>",
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True) # End card

# Footer
st.markdown(
    "<div style='text-align: center; color: #444; font-size: 0.8rem; margin-top: 3rem;'>"
    "Powered by Hybrid Engine: DeepFilterNet + Noisereduce"
    "</div>", 
    unsafe_allow_html=True
)
