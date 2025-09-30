import sys
import json
import wave
from pathlib import Path
import audioop


def read_wave(path):
    with wave.open(path, 'rb') as wf:
        channels = wf.getnchannels()
        sample_width = wf.getsampwidth()
        sample_rate = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
    return frames, sample_rate, sample_width, channels


def frame_generator(frame_duration_ms, audio, sample_rate, sample_width):
    bytes_per_frame = int(sample_rate * (frame_duration_ms / 1000.0) * sample_width)
    offset = 0
    while offset + bytes_per_frame <= len(audio):
        yield audio[offset:offset + bytes_per_frame]
        offset += bytes_per_frame


def vad_detect(frames, sample_rate, frame_ms):
    try:
        import webrtcvad
    except Exception:
        return None  # caller will use fallback
    vad = webrtcvad.Vad(2)  # 0-3 aggressiveness
    results = [vad.is_speech(f, sample_rate) for f in frames]
    return results


def energy_detect(frames, sample_width):
    rms = [audioop.rms(f, sample_width) for f in frames]
    mean_rms = sum(rms) / max(len(rms), 1)
    threshold = max(mean_rms * 1.2, 500)  # heuristic
    results = [r > threshold for r in rms]
    return results


def frames_to_timestamps(boolean_frames, frame_duration_ms, min_speech_ms=200, merge_gap_ms=200):
    timestamps = []
    in_speech = False
    frame_s = frame_duration_ms / 1000.0
    start_frame = None
    for i, val in enumerate(boolean_frames):
        if val and not in_speech:
            in_speech = True
            start_frame = i
        if not val and in_speech:
            end_frame = i
            start_time = start_frame * frame_s
            end_time = end_frame * frame_s
            if (end_time - start_time) * 1000 >= min_speech_ms:
                timestamps.append({"start": round(start_time, 2), "end": round(end_time, 2)})
            in_speech = False
    if in_speech:
        start_time = start_frame * frame_s
        end_time = len(boolean_frames) * frame_s
        if (end_time - start_time) * 1000 >= min_speech_ms:
            timestamps.append({"start": round(start_time, 2), "end": round(end_time, 2)})

    # merge small gaps
    merged = []
    for seg in timestamps:
        if not merged:
            merged.append(seg)
        else:
            prev = merged[-1]
            gap = seg["start"] - prev["end"]
            if gap * 1000 <= merge_gap_ms:
                merged[-1]["end"] = seg["end"]
            else:
                merged.append(seg)
    return merged


def detect_speech(input_wav, output_json="output/timestamps.json", frame_ms=30):
    Path("output").mkdir(exist_ok=True)
    audio, sample_rate, sample_width, channels = read_wave(input_wav)
    assert channels == 1, "Audio must be mono"
    assert sample_width == 2, "Audio must be 16-bit WAV (sample width 2)"

    frames = list(frame_generator(frame_ms, audio, sample_rate, sample_width))

    vad_results = vad_detect(frames, sample_rate, frame_ms)
    if vad_results is None:
        print("[INFO] webrtcvad not available, using energy-based detection (fallback).")
        boolean_frames = energy_detect(frames, sample_width)
    else:
        print("[INFO] using webrtcvad detection")
        boolean_frames = vad_results

    timestamps = frames_to_timestamps(boolean_frames, frame_ms)
    with open(output_json, "w") as f:
        json.dump(timestamps, f, indent=2)
    print(f"[INFO] Detected {len(timestamps)} speech segments → {output_json}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python 2_detect_speech_timestamps.py <input_wav>")
        sys.exit(1)
    detect_speech(sys.argv[1])
