"""Write compositions/captions.html: 2-3 word groups, timed to the edited speech, key words in gold.
usage: python captions.py <project>     (reads work/edit_tx.json + work/captions.json)
captions.json = {"fix": {"27": "cedi"}, "merge": [[5, 6]], "key": ["heat", "backup"], "last": 92.9, "top": 1560}
fix indexes come from: python words.py work/edit_tx.json --index (indexes BEFORE merges)."""
import json, re, html, sys, os

P = sys.argv[1]
os.chdir(os.path.join(P, "work"))
cfg = json.load(open("captions.json", encoding="utf-8"))
words = json.load(open("edit_tx.json", encoding="utf-8"))
for i, t in cfg.get("fix", {}).items():          # {"index": "corrected word"}
    words[int(i)]["text"] = t
for keep, drop in sorted(cfg.get("merge", []), key=lambda x: -x[1]):   # [[keep, drop]]: join two words into one
    words[keep]["end"] = words[drop]["end"]; del words[drop]
KEY = set(k.lower() for k in cfg.get("key", []))  # gold key words
LAST = float(cfg["last"])                         # length of edit-stab.mp4
TOP = int(cfg.get("top", 1560))
groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    gap = (nxt["start"] - w["end"]) if nxt else 9
    end_punct = re.search(r"[.,?!]$", w["text"])
    chars = sum(len(x["text"]) + 1 for x in cur)
    orphan = nxt is not None and re.search(r"[.,?!]$", nxt["text"]) and chars + len(nxt["text"]) <= 19 and gap < 0.15
    if end_punct or gap >= 0.15 or (len(cur) >= 3 and not orphan) or len(cur) >= 4 or (chars > 15 and not orphan):
        groups.append(cur); cur = []
if cur: groups.append(cur)

LAST = 92.9
out, js = [], []
for gi, g in enumerate(groups):
    s = max(g[0]["start"] - 0.04, 0.12)
    nxt = groups[gi + 1][0]["start"] - 0.04 if gi + 1 < len(groups) else g[-1]["end"] + 0.4
    e = min(max(g[-1]["end"] + 0.12, s + 0.35), nxt, LAST)
    if s >= LAST: break
    spans = []
    for w in g:
        t = w["text"].strip()
        k = re.sub(r"[^a-z0-9.,]", "", t.lower())
        cls = "w k" if (k in KEY or k.rstrip(".,?") in KEY) else "w"
        spans.append(f'<span class="{cls}">{html.escape(t)}</span>')
    gid = f"cg{gi}"
    out.append(f'    <div id="{gid}" class="cg clip" data-start="{s:.2f}" data-duration="{e - s:.2f}">{" ".join(spans)}</div>')
    js.append(f'    pop("#{gid}", {s:.2f}, {e:.2f});')

page = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    .cg {{ position: absolute; left: 0; top: {TOP}px; width: 1080px; text-align: center; font-family: "Montserrat", sans-serif; font-weight: 800;
      font-size: 68px; line-height: 1.1; color: #ffffff; letter-spacing: -0.01em; overflow: visible; padding: 0 70px;
      -webkit-text-stroke: 12px #0a0f3c; paint-order: stroke fill; text-shadow: 0 8px 18px rgba(10, 15, 60, 0.35); }}
    .cg .w {{ display: inline-block; }}
    .cg .k {{ color: #ffb44a; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(out)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const pop = (g, s, e) => {{
      tl.fromTo(`${{g}} .w`, {{ opacity: 0, y: 14, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.14, ease: "power3.out", stagger: 0.06 }}, s);
      tl.to(g, {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, e - 0.08);
    }};
{chr(10).join(js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
open("../compositions/captions.html", "w", encoding="utf-8").write(page)
print("groups", len(out))
for g in groups[:12]: print(" | ", " ".join(w["text"] for w in g))
