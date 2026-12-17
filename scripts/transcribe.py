"""Word-level transcript with faster-whisper (offline, CPU).
usage: python transcribe.py <video> <out.json> ["comma, separated, names"] [model]
Default model small.en (fast). Feeds numpy audio via ffmpeg (PyAV-free). Prints sentence lines while it runs."""
import json, sys, subprocess, numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
prompt = sys.argv[3] if len(sys.argv) > 3 else None
model = sys.argv[4] if len(sys.argv) > 4 else "small.en"
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=3)
segs, _ = m.transcribe(audio, word_timestamps=True, initial_prompt=prompt, vad_filter=False, beam_size=5)
words = []
for s in segs:
    for w in s.words:
        words.append({"id": f"w{len(words)}", "text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
json.dump(words, open(out, "w", encoding="utf-8"), indent=1)
print("words:", len(words))
