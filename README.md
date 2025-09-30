### Speech Segmentation Project

This project extracts mono 16 kHz WAV audio from a video, detects speech timestamps (using `webrtcvad` when available, otherwise an energy-based fallback), and segments the audio into per-speech clips.

### Features
- Extract audio from `.mp4` or `.mkv` using `ffmpeg`
- Detect speech timestamps to `output/timestamps.json`
- Segment audio into `output/segments/segment_XX.wav`

### Requirements
- Python 3.9+
- `ffmpeg` installed and on PATH
- A virtual environment (recommended)

### Installation
1. Create and activate a virtual environment:
   - Windows (PowerShell):
     ```bash
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - Linux/Mac:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Usage
You can run the steps individually or use the helper scripts.

#### One-shot scripts
- Windows:
  ```bash
  run_all.bat path\to\input_video.mp4
  ```
- Linux/Mac:
  ```bash
  chmod +x run_all.sh
  ./run_all.sh path/to/input_video.mp4
  ```

#### Individual steps
1) Extract mono 16kHz WAV:
```bash
python 1_extract_audio.py path/to/input_video.mp4
```
Output: `output/extracted_audio.wav`

2) Detect speech timestamps:
```bash
python 2_detect_speech_timestamps.py output/extracted_audio.wav
```
Output: `output/timestamps.json`

3) Segment audio:
```bash
python 3_segment_audio.py output/extracted_audio.wav
```
Output: WAV files under `output/segments/`

### Notes
- If `webrtcvad` is not installed or fails to import, the script will automatically fall back to an energy-based detector via `audioop`.
- Ensure `ffmpeg` is installed and accessible from your shell.

### VS Code
Open the workspace folder in VS Code. Launch configurations are provided in `.vscode/launch.json`.



### Graphical UI (Streamlit)
You can also run a simple UI to upload a video and process everything in one place.

- Install dependencies (ensure your venv is activated):
  ```bash
  pip install -r requirements.txt
  ```

- Windows (PowerShell):
  ```bash
  .\run_ui.bat
  ```

- Linux/Mac:
  ```bash
  chmod +x run_ui.sh
  ./run_ui.sh
  ```

Then open your browser to `http://localhost:8501`.

UI settings let you adjust frame size, minimum speech duration, and gap merge threshold. The app will try to use `webrtcvad` when available, otherwise it falls back to energy-based detection.

