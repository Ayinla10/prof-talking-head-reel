"""Turn a captured article into a split-screen proof scene that zooms in on each highlighted line.
usage: python make_proof.py <project> <spec.json>
spec.json = {
  "id": "p01", "file": "p01-cause", "duration": 4.85,
  "capture": "work/proof/citi.png",          # from capture.py (has a .json of phrase boxes beside it)
  "crop": [400, 1900],                        # CSS px range of the page to keep (skip ads / nav)
  "image": "citi.jpg",                        # written to assets/proof/
  "alt": "Citi Newsroom, 11 Dec 2026: ...",
  "source": "SOURCE &middot; <b>Citi Newsroom</b> &middot; 11 Dec 2026",
  "start_view": [850, 300, 0.5647],           # [cx, cy, scale] in sheet px; 0.5647 = whole page width
  "steps": [                                   # in scene-local seconds, timed to the words
    {"at": 0.65, "zoom": [840, 2070, 0.7]},
    {"at": 1.2, "hl": "not a cyber breach linked to the recent attacks on the financial sector"},
    {"at": 1.25, "tag": "NOT HACKERS", "color": "navy", "left": 560, "until": 2.1}
  ]
}
"hl" is a phrase captured by capture.py (each of its line boxes is highlighted in turn).
Sheet px = CSS px * 1700/900 (minus the crop top). A line must fit the 960 px window: scale <= 960 / line width.
Tags sit at top 640 over the bottom of the sheet; hold every tag >= 0.5 s + 0.3 s per word."""
import json, sys, os
from PIL import Image
P, spec = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
K = 1700 / 900
cap = os.path.join(P, spec["capture"]); boxes = json.load(open(cap + ".json", encoding="utf-8"))["boxes"]
y0, y1 = spec["crop"]
Image.open(cap).convert("RGB").crop((0, y0 * 2, 1800, y1 * 2)).save(os.path.join(P, "assets/proof", spec["image"]), quality=90)
id, dur = spec["id"], spec["duration"]
hls, tags, js = [], [], []
end_ids = [f"#{id}-sheet", f"#{id}-src"]
for n, st in enumerate(spec["steps"]):
    at = st["at"]
    if "zoom" in st:
        cx, cy, s = st["zoom"]
        js.append(f'    tl.to("#{id}-in", {{ ...Z({cx}, {cy}, {s}), duration: {st.get("dur", 0.6)}, ease: "power3.inOut" }}, {at});')
    if "hl" in st:
        rs = boxes[st["hl"]]; t = at
        for k, r in enumerate(rs):
            hid = f"{id}-h{n}-{k}"
            hls.append(f'        <div class="hl" id="{hid}" style="left:{r["x"]*K-4:.0f}px;top:{(r["y"]-y0)*K-4:.0f}px;width:{r["w"]*K+8:.0f}px;height:{r["h"]*K+8:.0f}px"></div>')
            d = max(0.15, min(0.45, r["w"] / 900))
            js.append(f'    HL("#{hid}", {t:.2f}, {d:.2f});'); t += d
    if "tag" in st:
        tid = f"{id}-t{n}"; until = st.get("until", dur - 0.3)
        tags.append(f'    <div id="{tid}" class="tag {st.get("color", "red")} clip" data-start="{at}" data-duration="{until - at + 0.05:.2f}" style="left:{st.get("left", 130)}px;top:640px">{st["tag"]}</div>')
        js.append(f'    TAG("#{tid}", {at}, {st.get("rot", -3)});')
        if until < dur - 0.3: js.append(f'    tl.to("#{tid}", {{ opacity: 0, scale: 0.8, duration: 0.2, ease: "power2.in" }}, {until - 0.2:.2f});')
        else: end_ids.append(f"#{tid}")
cx, cy, s = spec["start_view"]
html = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Montserrat", sans-serif; }}
    .sheet {{ position: absolute; left: 60px; top: 160px; width: 960px; height: 640px; background: #fff; border-radius: 26px; overflow: hidden; box-shadow: 0 20px 44px rgba(10, 15, 60, 0.28); }}
    .sheet-in {{ position: absolute; left: 0; top: 0; width: 1700px; transform-origin: 0 0; }}
    .sheet-in img {{ display: block; width: 1700px; }}
    .hl {{ position: absolute; background: #ffb43c; mix-blend-mode: multiply; opacity: 0.6; border-radius: 6px; transform-origin: 0 50%; }}
    .src {{ position: absolute; left: 60px; top: 814px; height: 54px; padding: 0 24px; border-radius: 14px; background: #2e4573; color: #fff; font-weight: 700; font-size: 28px; line-height: 54px; white-space: nowrap; }}
    .src b {{ color: #ffc46b; font-weight: 800; }}
    .tag {{ position: absolute; padding: 12px 24px; border-radius: 16px; color: #fff; font-family: "League Gothic", sans-serif; font-size: 62px; line-height: 1; box-shadow: 0 14px 28px rgba(10, 15, 60, 0.3); white-space: nowrap; }}
    .red {{ background: #d93a2b; }} .navy {{ background: #0a0f3c; }}
  </style>
  <div id="root" data-composition-id="{id}" data-width="1080" data-height="1920">
    <div id="{id}-sheet" class="sheet clip" data-start="0" data-duration="{dur - 0.05:.2f}">
      <div class="sheet-in" id="{id}-in">
        <img src="assets/proof/{spec["image"]}" alt="{spec["alt"]}" />
{chr(10).join(hls)}
      </div>
    </div>
    <div id="{id}-src" class="src clip" data-start="0.2" data-duration="{dur - 0.25:.2f}">{spec["source"]}</div>
{chr(10).join(tags)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const Z = (cx, cy, s) => ({{ scale: s, x: Math.min(0, Math.max(960 - 1700 * s, 480 - cx * s)), y: Math.min(0, 320 - cy * s) }});
    const HL = (s, at, d = 0.35) => tl.fromTo(s, {{ scaleX: 0 }}, {{ scaleX: 1, duration: d, ease: "power2.inOut" }}, at);
    const TAG = (s, at, r = -3) => tl.fromTo(s, {{ scale: 0.4, opacity: 0, rotation: r * 3 }}, {{ scale: 1, opacity: 1, rotation: r, duration: 0.35, ease: "back.out(2)" }}, at);
    tl.fromTo("#{id}-sheet", {{ y: 120, opacity: 0, rotation: -2 }}, {{ y: 0, opacity: 1, rotation: 0, duration: 0.55, ease: "expo.out" }}, 0);
    tl.fromTo("#{id}-src", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, 0.2);
    tl.set("#{id}-in", Z({cx}, {cy}, {s}), 0);
{chr(10).join(js)}
    tl.to({json.dumps(end_ids)}, {{ y: -80, opacity: 0, duration: 0.25, ease: "power3.in" }}, {dur - 0.3:.2f});
    window.__timelines["{id}"] = tl;
  </script>
</template>
'''
open(os.path.join(P, "compositions", spec["file"] + ".html"), "w", encoding="utf-8").write(html)
print("wrote compositions/%s.html with %d highlights, %d tags" % (spec["file"], len(hls), len(tags)))
