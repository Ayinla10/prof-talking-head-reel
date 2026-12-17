---
name: prof-talking-head-reel
description: Edits a raw selfie / talking-head phone recording into a polished 9:16 social reel (TikTok, Reels, Shorts, Facebook) in the CyberM-style news-explainer look - tight jump cuts at 1.15x, noise-reduced voice, stabilised footage, word-by-word captions with gold key words, animated cards above the speaker's head, split-screen PROOF scenes that zoom into real highlighted news articles with source and date, full-screen animated stories for analogies, an original composed music bed, short synced sound effects and a branded end card. Researches and captures the real sources for every claim and flags anything the source does not support. Use whenever the user drops a talking-head video and says "edit this", "edit this one too", "make it a reel", wants their recording cut and captioned with proof, or wants the same style as a previous reel - even if they don't say "skill".
---

# Talking-head reel (9:16, proof-backed)

Turns one raw phone recording of a person talking into a finished reel: the speaker's real shot stays fixed and
untouched, and everything else (cards, proofs, stories, captions, music, sound) is built around it in HyperFrames
(HTML rendered to MP4). One video takes about 1-2 hours of agent work plus a ~15 min render on a laptop CPU.

`SK = <this skill folder>/scripts` (Python 3.10+, ffmpeg with vid.stab, faster-whisper, Playwright with Edge or
Chrome, Pillow, numpy). Every script has a docstring with its usage. Run HyperFrames as
`npx --yes hyperframes@0.10.46 <command>` from the project folder.

Read before building: `references/style.md` (the look and the layout rules the user set),
`references/scenes.md` (how each scene type is built, with coordinates), `references/lessons.md`
(mistakes already paid for). The finished example in `examples/hot-room/` is the reference for quality:
copy its compositions as starting points.

## Ground rules

- **The real shot is sacred.** Never move, zoom, shrink, crop or cut out the speaker for effect. One fixed
  background. Never put text behind the head. Cards go above the head; proofs use a split screen; stories cover
  the full frame. (The user rejected a whole edit for breaking these.)
- **Never fabricate proof.** Every fact, number, quote or official claim gets its real source captured and
  highlighted with the source name and date. If the source says something different from the speaker, or nothing
  supports it, keep the speaker's words and TELL the user in the delivery note. Never invent a quote.
- **Captions follow what was said, not a script.** When a word is unclear, re-check it with `recheck.py`
  (medium.en); caption a correction only when a model heard it, and list every correction in the delivery note.
- **Ask nothing you can decide.** The style is fixed; only ask when the user's own content forces a choice.
- **One heavy job at a time** (whisper, render, browser capture). Two at once froze an 8 GB laptop.

## Workflow

1. **Set up.** `python SK/new_project.py <D:/.../NN-slug> <video> [--brand <folder>]`. It copies the video, the
   template and the bundled sound effects, and prints the size. Selfie sources are often 464x848; the template
   handles that.
2. **Transcribe.** `python SK/transcribe.py <p>/assets/src/raw.mp4 <p>/work/words.json "names, brands, jargon"`,
   then `python SK/words.py <p>/work/words.json` to read the word timings. Re-check unclear stretches:
   `python SK/recheck.py raw.mp4 0.5-12.5 94-106 --prompt "..."`.
3. **Plan the cut.** Write `work/segs.json`: `[start, end, "the words kept"]` per sentence in source seconds, in
   order. Keep the speaker's message; drop ad-libs, asides, false starts, repeated lines and long pauses. If the
   user gave a script, follow it, but say so when the speaker said something different on camera.
4. **Cut, denoise, stabilise, verify.** `python SK/cut.py <p>` then `python SK/stabilize.py <p>`, then
   transcribe `assets/src/edit-stab.mp4` to `work/edit_tx.json` and READ it: every kept word must be intact (a clipped
   first or last word means moving that boundary by 0.1-0.3 s and cutting again).
5. **Captions.** `python SK/words.py <p>/work/edit_tx.json --index`, then write `work/captions.json` (fixes by
   index, merges such as "2" + ".8", gold key words, `last` = edit-stab length) and run `python SK/captions.py <p>`.
6. **Proof research.** For every claim: web search, read the article (`pagetext.py <url> out.txt`), pick 1-2
   reputable sources with dates, then `python -I SK/capture.py <url> <p>/work/proof/<name>.png "exact phrase" ...`
   (all phrases must be found). Note what matches and what does not.
7. **Plan the scenes** against `edit_tx.json` word times (see `references/scenes.md`): a hook card, one proof per
   claim (split screen, 4-6 s, 2-3 zooms), 1-2 full-screen stories for analogies or examples, a card every 3-6 s
   elsewhere, an end scene (comment / share prompt then the end card). Write `work/scenes.json`, run
   `python SK/build_index.py <p>`, generate proofs with `python SK/make_proof.py <p> <spec.json>`, and write the
   cards and stories by hand (copy from `examples/hot-room/compositions/`).
8. **Music and sound.** `python SK/music.py <p> <length> <end-card start> [dm|am]` and `work/cues.json`, then
   `python SK/sfx.py <p> <length>`. Each sound needs a cause on screen; never a long glitch or riser under speech.
9. **Check and look.** `npx hyperframes check --json` until 0 errors; fix "line_unread" holds and tweens past their
   clip. Then `npx hyperframes snapshot --at t1,t2,...` (about 30 moments: every scene's busiest frame) and READ the
   contact sheets: cut-off text, labels over icons, tags hiding the highlight, anything washed out. Fix and
   re-snapshot the changed moments.
10. **Render and finish.** `npx --yes hyperframes@0.10.46 render -q delivery -o renders/reel.mp4` (in the
    background; ~15 min for 100 s), then `python SK/finalize.py <p>`: -14.5 LUFS, a 720p preview and the screech
    scan. Investigate any window over +12 dB that lasts more than 0.5 s.
11. **Deliver** (`references/delivery.md`): send the preview, give the full-quality path, what was done, every
    flag (source mismatches, caption corrections, upscaling), the screech result, and a numbered manual check
    with exact times, what success looks like and what failure looks like.
