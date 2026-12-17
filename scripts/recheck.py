"""Settle unclear words: re-transcribe short source ranges with the bigger medium.en model.
usage: python recheck.py <video> "a-b" "a-b" ... [--prompt "names, terms"]
e.g.   python recheck.py raw.mp4 0.5-12.5 94-106 --prompt "MTN, NCA, WhatsApp"
Trust medium.en over small.en when they disagree; never caption a word neither model heard."""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
args = sys.argv[1:]; prompt = None
if "--prompt" in args:
    i = args.index("--prompt"); prompt = args[i + 1]; del args[i:i + 2]
src, ranges = args[0], [tuple(map(float, r.split("-"))) for r in args[1:]]
m = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=3)
for a, b in ranges:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), beam_size=5, initial_prompt=prompt)
    print(f"{a}-{b} |", " ".join(s.text.strip() for s in segs), flush=True)
