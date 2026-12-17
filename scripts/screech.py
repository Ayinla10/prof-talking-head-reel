"""Flag 0.5 s windows where high-frequency energy (>4 kHz) in the final mix is >12 dB above the voice alone."""
import subprocess, sys, numpy as np

def hf(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-af", "highpass=f=4000,highpass=f=4000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32); w = 8000
    n = len(a) // w
    return 10 * np.log10((a[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12)

mix, voice = hf(sys.argv[1]), hf(sys.argv[2])
n = min(len(mix), len(voice))
d = mix[:n] - voice[:n]
bad = [(i * 0.5, round(float(d[i]), 1)) for i in range(n) if d[i] > 12 and mix[i] > -60]
print("windows over +12 dB:", len(bad))
for t, x in bad: print(f"  {t:6.1f}s  +{x} dB")
