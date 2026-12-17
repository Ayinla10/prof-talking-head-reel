"""Place sound effects into index.html between the <!-- SFX:BEGIN --> / <!-- SFX:END --> markers.
usage: python sfx.py <project> <video_length_s>     (reads work/cues.json)
Every cue needs a cause on screen (a card landing, a stamp, a swipe). Each sound is capped at 1.2 s.
Files: assets/sfx/<name>.mp3 (copied by new_project.py). Keep volumes 0.14-0.45; no glitch sounds under speech."""
import subprocess, re, json, sys, os

P, LEN = sys.argv[1], float(sys.argv[2])
os.chdir(os.path.join(P, "work"))
CUES = json.load(open("cues.json", encoding="utf-8"))   # [[time, "file", volume, (max length)], ...]
dur = {}
lines = []
for i, (t, f, v, *mx) in enumerate(CUES):
    if f not in dur:
        dur[f] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                       f"../assets/sfx/{f}.mp3"], capture_output=True, text=True).stdout)
    d = min(dur[f], LEN - t, mx[0] if mx else 1.2)
    lines.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{t:.2f}" data-duration="{d:.2f}" '
                 f'data-track-index="{11 if f == 'riser' else 7 + i % 4}" data-volume="{v}"></audio>')
p = "../index.html"
s = open(p, encoding="utf-8").read()
s = re.sub(r"<!-- SFX:BEGIN -->.*<!-- SFX:END -->", "<!-- SFX:BEGIN -->\n" + "\n".join(lines) + "\n      <!-- SFX:END -->", s, flags=re.S)
open(p, "w", encoding="utf-8").write(s)
print(len(lines), "cues placed")
