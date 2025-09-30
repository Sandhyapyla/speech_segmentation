import sys
import json
from pydub import AudioSegment
from pathlib import Path


def segment_audio(input_file, timestamps_file="output/timestamps.json", out_dir="output/segments"):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    audio = AudioSegment.from_wav(input_file)
    with open(timestamps_file, "r") as f:
        timestamps = json.load(f)
    for i, seg in enumerate(timestamps, 1):
        start_ms = int(seg["start"] * 1000)
        end_ms = int(seg["end"] * 1000)
        segment = audio[start_ms:end_ms]
        filename = f"{out_dir}/segment_{i:02d}.wav"
        segment.export(filename, format="wav")
        print(f"[INFO] Exported {filename}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python 3_segment_audio.py <input_wav>")
        sys.exit(1)
    segment_audio(sys.argv[1])
