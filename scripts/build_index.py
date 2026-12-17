"""Write the root index.html from work/scenes.json.
usage: python build_index.py <project>
scenes.json = {
  "length": 97.5,             # whole video (speech + end card)
  "video": 92.9,              # length of assets/src/edit-stab.mp4
  "splits": [[7.55, 12.3]],   # split-screen windows for proofs [shot slides down, shot comes back]
  "scenes": [["c01", "c01-hook", 0, 7.6, 13], ...]   # id, file in compositions/, start, duration, z (13 card/proof, 15 full-screen)
}
Layout (selfie upscaled to 1080x1974): NORMAL shot at y=170 (cards above the head, y 185-640; captions top 1560);
SPLIT shot at y=486, proof sheet 160-800, captions shifted -680 (they sit just under the source chip)."""
import json, sys, os
P = sys.argv[1]
c = json.load(open(os.path.join(P, "work", "scenes.json"), encoding="utf-8"))
L, V = c["length"], c["video"]
rows = []
for i, (id, f, s, d, z) in enumerate(c["scenes"]):
    rows.append(f'      <div id="{id}" class="host clip" style="z-index:{z}" data-composition-id="{id}" data-composition-src="compositions/{f}.html"\n'
                f'        data-start="{s}" data-duration="{d}" data-track-index="{4 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "index.html"), encoding="utf-8").read()
html = (tpl.replace("{{LEN}}", str(L)).replace("{{VID}}", str(V)).replace("{{SCENES}}", "\n".join(rows))
        .replace("{{SPLITS}}", json.dumps(c["splits"])))
open(os.path.join(P, "index.html"), "w", encoding="utf-8").write(html)
print("index.html:", len(rows), "scenes,", len(c["splits"]), "split windows,", L, "s")
