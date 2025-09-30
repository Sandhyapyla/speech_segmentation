import os
import sys
import json
from pathlib import Path
import tempfile
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))


def load_functions():
    # Lazy import of local scripts
    import importlib.util
    def load_module_from_path(module_name: str, file_path: Path):
        spec = importlib.util.spec_from_file_location(module_name, str(file_path))
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load module {module_name} from {file_path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)  # type: ignore[attr-defined]
        return module

    extract = load_module_from_path('extract_audio_mod', PROJECT_ROOT / '1_extract_audio.py')
    detect = load_module_from_path('detect_timestamps_mod', PROJECT_ROOT / '2_detect_speech_timestamps.py')
    segment = load_module_from_path('segment_audio_mod', PROJECT_ROOT / '3_segment_audio.py')
    return extract, detect, segment


st.set_page_config(page_title="Speech Segmentation UI", layout="centered")
st.title("Speech Segmentation")
st.caption("Upload a video (.mp4/.mkv), extract audio, detect speech, and export segments.")

with st.sidebar:
    st.header("Detection Settings")
    frame_ms = st.slider("Frame size (ms)", min_value=10, max_value=30, value=30, step=10)
    min_speech_ms = st.slider("Min speech length (ms)", min_value=100, max_value=1000, value=200, step=50)
    merge_gap_ms = st.slider("Merge gap (ms)", min_value=50, max_value=1000, value=200, step=50)
    use_webrtcvad = st.checkbox("Force webrtcvad (if available)", value=True)


uploaded = st.file_uploader("Upload video (.mp4, .mkv)", type=["mp4", "mkv"])

if 'last_run' not in st.session_state:
    st.session_state['last_run'] = None

if uploaded:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        input_video_path = tmpdir_path / uploaded.name
        with open(input_video_path, 'wb') as f:
            f.write(uploaded.getbuffer())

        output_dir = PROJECT_ROOT / 'output'
        output_dir.mkdir(exist_ok=True)
        extracted_wav = output_dir / 'extracted_audio.wav'
        timestamps_json = output_dir / 'timestamps.json'
        segments_dir = output_dir / 'segments'

        extract, detect, segment = load_functions()

        run = st.button("Run Segmentation")
        if run:
            try:
                with st.status("Processing...", expanded=True) as status:
                    st.write("Extracting audio to mono 16kHz...")
                    extract.extract_audio(str(input_video_path), str(extracted_wav))
                    st.write("Detecting speech timestamps...")
                    # monkeypatch options via kwargs if available
                    # our detect function signature supports frame_ms; adjust others via constants
                    # We'll temporarily modify defaults by re-implementing small wrapper
                    # Call detect with provided frame size, then post-process timestamps for min/merge
                    audio, sr, sw, ch = detect.read_wave(str(extracted_wav))
                    frames = list(detect.frame_generator(frame_ms, audio, sr, sw))
                    vad_results = detect.vad_detect(frames, sr, frame_ms) if use_webrtcvad else None
                    if vad_results is None:
                        st.write("Using energy-based detection (fallback)")
                        boolean_frames = detect.energy_detect(frames, sw)
                    else:
                        st.write("Using webrtcvad detection")
                        boolean_frames = vad_results
                    timestamps = detect.frames_to_timestamps(boolean_frames, frame_ms, min_speech_ms=min_speech_ms, merge_gap_ms=merge_gap_ms)
                    with open(timestamps_json, 'w') as f:
                        json.dump(timestamps, f, indent=2)
                    st.write(f"Found {len(timestamps)} segments")

                    st.write("Exporting segments...")
                    segment.segment_audio(str(extracted_wav), str(timestamps_json), str(segments_dir))
                    status.update(label="Done", state="complete")

                st.session_state['last_run'] = {
                    'wav': str(extracted_wav),
                    'timestamps': str(timestamps_json),
                    'segments_dir': str(segments_dir),
                    'num_segments': len(timestamps),
                }
            except Exception as e:
                st.error(f"Error: {e}")

if st.session_state.get('last_run'):
    info = st.session_state['last_run']
    st.subheader("Results")
    st.write(f"Audio: `{info['wav']}`")
    st.write(f"Timestamps: `{info['timestamps']}`")
    st.write(f"Segments folder: `{info['segments_dir']}`")
    st.write(f"Segments: {info['num_segments']}")

    segments_dir = Path(info['segments_dir'])
    if segments_dir.exists():
        files = sorted([p for p in segments_dir.glob('segment_*.wav')])
        for p in files[:10]:
            st.audio(str(p))


