"""Print a transcript as text[start-end] (or index:text@start with --index) for planning cuts and caption fixes.
usage: python words.py <words.json> [--index]"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
w = json.load(open(sys.argv[1], encoding="utf-8"))
if "--index" in sys.argv:
    print(" ".join(f"{i}:{x['text']}@{x['start']:.2f}" for i, x in enumerate(w)))
else:
    line = ""
    for x in w:
        line += f"{x['text']}[{x['start']:.2f}-{x['end']:.2f}] "
        if len(line) > 150: print(line); line = ""
    print(line)
