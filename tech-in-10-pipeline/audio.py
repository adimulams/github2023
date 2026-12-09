"""Usage: python audio.py slug1 slug2 ...   (run from the work dir; writes {slug}_{i}.wav and {slug}.json there)
Needs kokoro-onnx + soundfile. Model files: $TTS_DIR (default ~/tts) with kokoro-v1.0.onnx and voices-v1.0.bin."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soundfile as sf
from topics import ALL
from kokoro_onnx import Kokoro
T = os.environ.get("TTS_DIR", os.path.expanduser("~/tts"))
k = Kokoro(f"{T}/kokoro-v1.0.onnx", f"{T}/voices-v1.0.bin")
want = set(sys.argv[1:])
for v in ALL:
    if v["slug"] not in want: continue
    timings = []; t = 0.25
    for i, s in enumerate(v["narr"]):
        a, sr = k.create(s, voice="am_michael", speed=1.12, lang="en-us")
        sf.write(f"{v['slug']}_{i}.wav", a, sr)
        timings.append((t, t + len(a) / sr)); t += len(a) / sr + 0.3
    json.dump(dict(timings=timings, total=t + 0.3), open(f"{v['slug']}.json", "w"))
    print(v["slug"], round(t + 0.3, 2))
