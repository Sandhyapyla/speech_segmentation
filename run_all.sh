#!/bin/bash
if [ -z "$1" ]; then
  echo "Usage: ./run_all.sh input.mp4"
  exit 1
fi
source venv/bin/activate
python 1_extract_audio.py "$1"
python 2_detect_speech_timestamps.py output/extracted_audio.wav
python 3_segment_audio.py output/extracted_audio.wav
echo "Done. Check output/segments and output/timestamps.json"
