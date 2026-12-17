# Style and layout rules

The look comes from a CyberM news-explainer reel the user picked, then corrected over three delivered videos.

## The look
- Vertical 1080x1920, 30 fps. The speaker's real recording fills the frame, fixed, from about y=170 down.
- One fixed background for the whole film (`compositions/bg.html`: a soft daylight-office wash). Never change it.
- Cards: white, rounded 34 px, soft navy shadow, 940x430 at left 70 / top 195 (the zone above the head,
  y 185-640; the head top sits near y 664). Headlines in League Gothic, body in Montserrat 700-800.
- Brand colours: suit blue #2E4573, navy ink #0A0F3C, gold-orange #C77417 (gradient from #8A4206), danger red
  #D93A2B, success green #22A55A, highlight amber #FFB43C. Swap these for another brand in one pass.
- Captions: 2-3 words at a time, Montserrat 800, 68 px, white with a 12 px navy stroke, centred at top 1560, key
  words in gold (#FFB44A). Each word pops in (opacity, y 14, scale 0.92 -> 1, 0.14 s, 0.06 s stagger).
- Cutting: jump cuts on every pause, 1.15x speed, no ad-libs. Voice: highpass 90 Hz + afftdn + loudnorm.
- Full-screen stories and the end card sit on a GLASSY WHITE stage, never a brand-colour background (user rule,
  2026-12-17): white-to-#E7ECF5 gradient, two or three soft brand-colour light blobs drifting slowly, and one big
  frosted glass panel (left 40, top 80, 1000x1430, radius 60, white 82%->42% gradient, 2 px white border,
  backdrop blur 34 px, soft navy shadow). Titles navy #0A0F3C with the key word in gold or red; kicker in gold.
  Every element is in the brand colours. Copy the `.gbg` block from `examples/hot-room/compositions/st1-heat.html`.
- Graphics must look real and premium, not clip-art: gradients and a light source on every object, soft contact
  shadows, glass reflections, real-device detail (phone with titanium edge, island and status bar; laptop with
  aluminium base; server racks with vents and glowing LEDs; a breaker panel with hazard stripe). No cartoon people:
  show a person as an avatar card, a hand action as the object moving (a lever dropping).
- Ending: a comment or share prompt card while the speaker asks, then a full-screen brand card (navy signature,
  one-line takeaway, a button that a cursor clicks).

## Layout rules the user set (do not break)
1. NEVER move, resize or zoom the speaker for effect. No corner shrink, no punch-ins, no cutout.
2. NEVER put text behind the head; nothing sits between the head and the camera.
3. ONE background, all film long.
4. Cards above the head. Big proofs use a SPLIT screen: the proof sheet takes the top (y 160-800), the shot slides
   down to y=486 (0.45 s, power3.inOut) and the captions move up 680 px so they sit under the source chip.
5. Stories and analogies take the speaker OUT: a full-screen animation (z 15) while the voice continues.
6. ZOOM into the proof when highlighting a line (2-3 zooms per proof scene).
7. Sound effects are short (capped at 1.2 s); never a long glitch or screech under speech.
8. Every edit gets noise reduction, stabilisation and an original music bed.

## Pacing
- Something changes on screen every 2-4 s. A card lives 3-8 s and changes state inside (a stamp, a swap, a
  counter, an icon landing) on the spoken word.
- Every text holds at least 0.5 s + 0.3 s per word before it leaves.
- Animations land ON the word (use `edit_tx.json` start times; scene-local time = global - scene start).
