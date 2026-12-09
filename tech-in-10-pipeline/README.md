# Tech in 10 – CCA-F Shorts pipeline

Files: `topics.py` (all video specs, in order), `spec.py` (videos 1-3), `audio.py` (voiceover + timings), `render.py` (frames + music + mp4).

Setup (fresh machine):
1. `pip install --break-system-packages kokoro-onnx soundfile numpy pillow`; ffmpeg must exist.
2. Voice model files into `~/tts/`: `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the GitHub release `model-files-v1.0` of `thewh1teagle/kokoro-onnx`.
3. Font: DM Sans variable TTF (`DMSans[opsz,wght].ttf`), e.g. from github.com/google/fonts (ofl/dmsans). render.py finds it under /usr/share/fonts or ~, or set FONT_PATH.

Per video (run from an empty work dir):
`python PIPELINE/audio.py <slug>` then `python PIPELINE/render.py <slug>` -> `<slug>.mp4` (1080x1920, about 15 s).
