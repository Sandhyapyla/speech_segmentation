@echo off
if "%~1"=="" (
  echo Usage: run_all.bat path\to\input_video.mp4
  goto :eof
)
set INPUT=%~1
call venv\Scripts\activate
python 1_extract_audio.py "%INPUT%"
python 2_detect_speech_timestamps.py output\extracted_audio.wav
python 3_segment_audio.py output\extracted_audio.wav
echo Done. Check output\segments and output\timestamps.json
pause
