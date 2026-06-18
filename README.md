# AI Noise Cancellation Studio

This is a web application that removes background noise from audio files using deep learning (Demucs).

## Features
- **Upload Audio**: Supports WAV, MP3, OGG, FLAC, and more.
- **AI Enhancement**: Uses `denoiser` (Demucs DNS64) for high-quality speech enhancement.
- **Presets**: Fast, Balanced, and Ultra modes.
- **Post-Processing**: Gentle high-pass filter and noise gating for smooth results.
- **Download**: Export the enhanced audio in various formats.

## Setup

1. **Install Dependencies**
   Ensure you have Python installed. It is recommended to use a virtual environment.
   ```bash
   pip install -r requirements.txt
   ```

   *Note: You may need FFmpeg installed for `pydub` to handle audio formats.*

2. **Run the App**
   ```bash
   streamlit run app.py
   ```

## Usage
1. Open the app in your browser (usually `http://localhost:8501`).
2. Upload an audio file.
3. Select a preset (Balanced is recommended).
4. Click **Remove Background Noise**.
5. Listen to the "Before" (Original) and "After" (Enhanced) previews.
6. Download the result.

## Project Structure
- `app.py`: Main Streamlit application.
- `src/`: Core logic and helper modules.
  - `enhancer.py`: Audio processing pipeline.
  - `model_loader.py`: Model loading utility.
