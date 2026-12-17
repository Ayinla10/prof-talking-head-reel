"""Compose an original music bed (no copyright): pad + sub pulse + pluck arpeggio + soft hats, mixed very low.
usage: python music.py <project> <length_s> <swell_from_s> [key]
key: "dm" (Dm-Bb-F-C, 96 BPM, default) or "am" (Am-F-C-G, 92 BPM). Swell = x1.8 under the end card.
Writes assets/music/bed.mp3 at about -31 LUFS so the voice stays on top."""
import numpy as np, subprocess, wave, sys, os
P, LEN, SWELL = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
KEY = sys.argv[4] if len(sys.argv) > 4 else "dm"
os.makedirs(os.path.join(P, "assets", "music"), exist_ok=True)
os.chdir(os.path.join(P, "work"))
SR, DUR, BPM = 44100, LEN, (96 if KEY == 'dm' else 92)
t = np.arange(int(SR * DUR)) / SR
beat = 60 / BPM; bar = 4 * beat
def midi(n): return 440 * 2 ** ((n - 69) / 12)
# Am - F - C - G (two bars each)
CH = [[62, 65, 69], [58, 62, 65], [53, 57, 60], [60, 64, 67]] if KEY == 'dm' else [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
ROOT = [50, 46, 41, 48] if KEY == 'dm' else [45, 41, 48, 43]
out = np.zeros_like(t)
rng = np.random.default_rng(7)
def lowpass(x, a):  # one-pole
    y = np.empty_like(x); acc = 0.0
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]; o = np.empty_like(seg)
        for j, v in enumerate(seg):
            acc += a * (v - acc); o[j] = acc
        y[i:i + 4096] = o
    return y
# pad: detuned triangle-ish voices, chord per 2 bars, crossfaded
seg = 2 * bar
pad = np.zeros_like(t)
for k in range(int(DUR / seg) + 1):
    c = CH[k % 4]; s0 = k * seg
    idx = (t >= s0 - 0.6) & (t < s0 + seg + 0.6)
    tt = t[idx] - s0
    env = np.clip((tt + 0.6) / 1.2, 0, 1) * np.clip((seg + 0.6 - tt) / 1.2, 0, 1)
    v = np.zeros_like(tt)
    for n in c + [c[0] + 12]:
        for d in (-0.08, 0.08):
            f = midi(n) * 2 ** (d / 12)
            v += np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt + 0.3)
    pad[idx] += v * env * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * tt))
pad /= np.max(np.abs(pad))
# sub pulse on each beat (root)
sub = np.zeros_like(t)
nb = int(DUR / beat)
for b in range(nb):
    s0 = b * beat; r = ROOT[int(s0 // seg) % 4]
    i0 = int(s0 * SR); n = int(0.5 * SR); tt = np.arange(n) / SR
    sub[i0:i0 + n] += (np.sin(2 * np.pi * midi(r - 12) * tt) * np.exp(-tt * 7))[:len(sub[i0:i0 + n])]
# pluck arpeggio in 8ths
arp = np.zeros_like(t)
for e in range(int(DUR / (beat / 2))):
    s0 = e * beat / 2; c = CH[int(s0 // seg) % 4]
    n_ = (c + [c[0] + 12])[[0, 1, 2, 3, 2, 1, 0, 2][e % 8]] + 12
    i0 = int(s0 * SR); n = int(0.4 * SR); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * midi(n_) * tt) + 0.3 * np.sin(2 * np.pi * 2 * midi(n_) * tt)) * np.exp(-tt * 9)
    arp[i0:i0 + n] += x[:len(arp[i0:i0 + n])] * (0.8 if e % 2 == 0 else 0.5)
# soft hi-hat ticks on off-beats
hat = np.zeros_like(t)
noise = rng.standard_normal(int(0.05 * SR))
noise = np.diff(noise, prepend=0)
for b in range(nb):
    i0 = int((b * beat + beat / 2) * SR); n = len(noise)
    hat[i0:i0 + n] += (noise * np.exp(-np.arange(n) / SR * 80))[:len(hat[i0:i0 + n])]
mix = 0.55 * pad + 0.45 * sub + 0.22 * arp / max(1e-9, np.max(np.abs(arp))) + 0.05 * hat / np.max(np.abs(hat))
# arrangement: arp + hats drop out under the two stories? no: keep low; intro fade, ending swell
env = np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1)
env *= np.where(t > SWELL, 1.8, 1.0)
mix *= env
mix /= np.max(np.abs(mix)) * 1.05
st = np.stack([mix, np.roll(mix, int(0.012 * SR))], 1)
with wave.open("bed.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "bed.wav", "-af", "lowpass=f=6000,loudnorm=I=-31:TP=-6:LRA=7",
                "-ar", "44100", "-b:a", "192k", "../assets/music/bed.mp3"], check=True)
print("ok")
