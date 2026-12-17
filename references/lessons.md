# Lessons (each cost a re-render or a rejected edit)

- GSAP `fromTo` renders its FROM state at time 0. A white flash (`fromTo({opacity: 0.9}, {opacity: 0})`) at 17.6 s
  washed out an entire story. For anything whose from-state is visible, use `tl.set(el, {...}, t)` then `tl.to(...)`.
- Never animate `letterSpacing` (it snaps); use scale. Use butt line caps on dashed strokes.
- `repeat: -1` is not allowed; give every yoyo a finite repeat that ends inside its clip.
- Hidden earlier screens in a story must go to opacity 0 after the swap, or the check flags text occlusion; add
  `data-layout-allow-overlap` / `data-layout-allow-occlusion` on full-screen story roots.
- Labels next to icons: check the snapshot. Labels sat on a phone icon, on a magnifier and off the card edge.
- Proof zoom: a line wider than 960 / scale gets its start or end cut off; zoom on half a line only if the
  highlighted half is what matters.
- Caption fixes are by index BEFORE merges; verify the neighbours after editing (a wrong index once overwrote
  "doesn't").
- Whisper small.en mishears local words ("cedi", "hackers", "water"); medium.en on a 10 s clip settles them.
- Some news sites time out headless; `capture.py` waits on "commit" with a 120 s limit. If it still fails, read the
  page in the browser pane first.
- A slow laptop: whisper during a browser capture froze the machine. Run heavy jobs one at a time.
- The music bed must stay around -31 LUFS before the final -14.5 LUFS normalise, or it fights the voice.
- Loud short sounds (click-soft, sparkle) show up in the screech scan as +25 dB windows; they are fine if under
  0.5-1.2 s, but keep clicks at volume 0.18-0.3.
- The user rejected navy brand-colour backgrounds on full-screen scenes and flat cartoon shapes: use the glassy
  white stage and realistic, shaded objects (see style.md). On white, a white flash does nothing: flash a warm tint.
- A `fromTo` with `repeat` ends on its TO state after any fade you put earlier; `set` the element hidden after the
  repeat finishes. Water or overlays that slide in from below must start fully off-frame (check frame 0 of the scene).
