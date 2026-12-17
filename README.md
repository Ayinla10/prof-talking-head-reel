# prof-talking-head-reel: a Claude Code skill

Drop in a raw selfie video of yourself talking. Claude turns it into a finished 9:16 reel for TikTok, Reels,
Shorts or Facebook. It cuts out every pause, cleans and steadies the recording, adds captions, and builds
animated cards around you. It also finds the **real news sources** behind your claims, then zooms into the
highlighted line with the source name and date on screen.

Built on [HyperFrames](https://hyperframes.heygen.com) (HTML rendered to video) and refined on three real
deliveries.

## Before and after

| Before: raw phone recording | After: the first 9 seconds | After: proof and story |
|:---:|:---:|:---:|
| ![before](docs/media/before.gif) | ![after](docs/media/after.gif) | ![after, proof and story](docs/media/after-proof-story.gif) |

![Before and after stills](docs/media/before-after.jpg)

▶ **[Watch the sample with sound](docs/media/before-after.mp4)** (42 s: 12 s of the raw clip, then the first 30 s of
the edit). The full example project is in [`examples/hot-room/`](examples/hot-room). It turns a 3-minute recording
about Ghana's MTN outage into a 1:37 reel with proofs from Citi Newsroom and Graphic Online.

## What it does

- **Cut:** removes every pause, false start, aside and repeated line, and speeds the result up to 1.15x. It keeps
  your exact words, and you can give it your script.
- **Clean sound:** a high-pass filter and noise reduction on the voice, an **original music bed composed on your
  machine** (no copyright risk), and short sound effects synced to what happens on screen. The final loudness is
  -14.5 LUFS, with a scan for harsh sounds over the voice.
- **Steady shot:** two-pass stabilisation. Your shot is never moved, zoomed or cut out.
- **Captions:** 2-3 words at a time, with key words in gold. Words the speech model can't hear clearly are
  checked again with a bigger model.
- **Proof:** it searches the web for each claim, captures the real article, and builds a split-screen scene that
  zooms into each highlighted line with the source and date. If the source says something different from you,
  it tells you instead of faking it.
- **Cards and stories:** animated cards sit above your head. Analogies become full-screen animated stories while
  your voice carries on, on a glassy white stage with realistic, shaded graphics in your brand colours. The video
  ends on a comment prompt and a branded end card.
- **Delivery:** a full-quality MP4, a phone preview under 30 MB, and a note listing every flag plus a step-by-step
  check with exact time codes.

## Use

In Claude Code:

```
/prof-talking-head-reel edit this: C:\Users\me\Downloads\my-video.mp4
```

You can also just drop the video into the chat and say "edit this one too". The skill triggers on its own. Add a
script, a brand colour, or "zoom into the proofs" if you want.

## How it works

| Step | Script | What happens |
|---|---|---|
| 1 | `new_project.py` | Creates the project, copies the video and the sound effects |
| 2 | `transcribe.py`, `recheck.py`, `words.py` | Word-level transcript (faster-whisper, offline); a bigger model settles unclear words |
| 3 | `cut.py` (`segs.json`) | Joins the kept sentences, snaps boundaries to silence, removes pauses, denoises the voice, applies 1.15x |
| 4 | `stabilize.py` | Two-pass vid.stab, then a re-transcription to check no word was clipped |
| 5 | `captions.py` (`captions.json`) | Caption groups, corrections and gold key words |
| 6 | `pagetext.py`, `capture.py` | Reads and screenshots each source article and finds the exact phrases |
| 7 | `build_index.py` (`scenes.json`), `make_proof.py` | Root timeline, split-screen windows and proof scenes; cards and stories are written per video |
| 8 | `music.py`, `sfx.py` (`cues.json`) | Original music bed and sound-effect placement |
| 9 | `npx hyperframes check` / `snapshot` | Layout, timing and contrast checks, then a frame-by-frame visual review |
| 10 | `npx hyperframes render`, `finalize.py` | Render, loudness, phone preview, harsh-sound scan |

The rules the look depends on are in [`references/style.md`](references/style.md). How each scene type is built is
in [`references/scenes.md`](references/scenes.md), and the mistakes already paid for are in
[`references/lessons.md`](references/lessons.md).

## Install

1. Install [Claude Code](https://claude.com/claude-code).
2. Install this skill:
   ```bash
   git clone https://github.com/Ayinla10/prof-talking-head-reel ~/.claude/skills/prof-talking-head-reel
   ```
3. Install the HyperFrames skills it builds on (once per machine). They also supply the sound-effect library:
   ```bash
   npx skills add heygen-com/hyperframes --all
   ```
4. Install the tools:
   - Node.js 20 or later.
   - FFmpeg with vid.stab. The standard builds include it. On Windows run `winget install Gyan.FFmpeg`; on macOS
     run `brew install ffmpeg`.
   - Python 3.10 or later, then: `pip install faster-whisper numpy pillow playwright`.
   - Microsoft Edge or Google Chrome, used for the article captures.

Restart Claude Code after installing so the skill shows up.

**Speed:** on a 4-core laptop with no GPU, the render takes about 15 minutes per 100 seconds of video, and one
full edit takes about 1-2 hours in total. Run one heavy job at a time on machines with 8 GB of RAM.

## Make it yours

- **Brand:** the colours are listed in `references/style.md`. To show your own signature on the end card, put a
  white PNG named `signature-white.png` in a folder and pass `--brand <folder>` to `new_project.py`.
- **Language:** the transcription uses English models (`small.en`, `medium.en`). For other languages, pass a
  multilingual model such as `small` or `medium`.

## License

[MIT](LICENSE): free to use, modify and share, as long as you keep the copyright notice. The sound effects are not
included. They are copied from the HyperFrames media-use skill on your machine under its own credits. News
captures made while editing belong to their publishers and are shown as cited proof.
