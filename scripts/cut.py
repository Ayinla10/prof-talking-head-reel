"""Cut the talking head from source segments, denoise the voice and speed it up.
usage: python cut.py <project>          (reads <project>/work/segs.json)
segs.json = [[start, end, "label (the words kept)"], ...] in SOURCE seconds, in order.
Each boundary snaps to the quietest 20 ms nearby; internal pauses >= 0.28 s are removed automatically.
Writes assets/src/edit.mp4, work/segments.json (segment map), work/edit_words.json (retimed words).
Voice chain: highpass 90 Hz + afftdn noise reduction + 1.15x + loudnorm -16 LUFS."""
import json, subprocess, sys, os, numpy as np

P = sys.argv[1]
os.chdir(os.path.join(P, "work"))
SRC = "../assets/src/raw.mp4"
SPEED = float(os.environ.get("SPEED", "1.15"))
SEGS = [tuple(s) for s in json.load(open("segs.json", encoding="utf-8"))]

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32)
win = 320  # 20 ms
rms = np.sqrt(np.convolve(a * a, np.ones(win) / win, mode="same"))

def quiet(t, lo, hi):
    i0, i1 = int((t + lo) * 16000), int((t + hi) * 16000)
    i0 = max(i0, 0); i1 = min(i1, len(rms) - 1)
    k = i0 + int(np.argmin(rms[i0:i1:80]) * 80)
    return k / 16000

segs = []
for s, e, lab in SEGS:
    s2 = quiet(s, -0.12, 0.10) - 0.03
    e2 = quiet(e, -0.10, 0.14) + 0.04
    # split at internal pauses >= 0.28 s (below -38 dB), keeping 0.09 s each side
    db = 20 * np.log10(rms[int(s2 * 16000):int(e2 * 16000):160] + 1e-9)
    quietf = db < -38
    cur = s2; k = 0; n = len(quietf)
    while k < n:
        if quietf[k]:
            j = k
            while j < n and quietf[j]: j += 1
            if (j - k) * 0.01 >= 0.28 and k > 0 and j < n:
                cs, ce = s2 + k * 0.01 + 0.09, s2 + j * 0.01 - 0.09
                segs.append((round(max(cur, 0), 3), round(cs, 3), lab)); cur = ce
            k = j
        else: k += 1
    segs.append((round(max(cur, 0), 3), round(e2, 3), lab))

# filter graph: trim each, short audio fades, concat, then speed
parts, labels = [], []
for i, (s, e, _) in enumerate(segs):
    d = e - s
    parts.append(f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}];"
                 f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS,"
                 f"afade=t=in:st=0:d=0.015,afade=t=out:st={d - 0.025:.3f}:d=0.025[a{i}];")
    labels.append(f"[v{i}][a{i}]")
fg = "".join(parts) + "".join(labels) + f"concat=n={len(segs)}:v=1:a=1[vc][ac];" \
     f"[vc]setpts=PTS/{SPEED},fps=30[vo];[ac]highpass=f=90,afftdn=nr=14:nf=-34:tn=1,atempo={SPEED},loudnorm=I=-16:TP=-1.5:LRA=9[ao]"
open("cut_filter.txt", "w").write(fg)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-/filter_complex", "cut_filter.txt",
                "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "../assets/src/edit.mp4"], check=True)

# segment map + retimed words
words = json.load(open("words.json", encoding="utf-8"))
out_t, smap, nw = 0.0, [], []
for i, (s, e, lab) in enumerate(segs):
    d = (e - s) / SPEED
    smap.append({"i": i, "src": [s, e], "out": [round(out_t, 3), round(out_t + d, 3)], "label": lab})
    for w in words:
        mid = (w["start"] + w["end"]) / 2
        if s <= mid <= e:
            nw.append({"text": w["text"], "start": round(out_t + max(w["start"] - s, 0) / SPEED, 3),
                       "end": round(out_t + min(w["end"] - s, e - s) / SPEED, 3), "seg": i})
    out_t += d
json.dump(smap, open("segments.json", "w"), indent=1)
json.dump(nw, open("edit_words.json", "w"), indent=1)
print("segments", len(segs), "edited length", round(out_t, 2), "s; words", len(nw))

