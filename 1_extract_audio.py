import sys
import subprocess
from pathlib import Path


def extract_audio(input_file, output_file="output/extracted_audio.wav"):
    Path("output").mkdir(exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-i", input_file,
        "-ac", "1",
        "-ar", "16000",
        output_file
    ]
    subprocess.run(cmd, check=True)
    print(f"[INFO] Extracted audio saved at {output_file}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python 1_extract_audio.py <input_video_or_audio>")
        sys.exit(1)
    extract_audio(sys.argv[1])
