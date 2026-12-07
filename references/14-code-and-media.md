# 14 - Code Slides, Animation, and Video

## Code slides

Code is evidence in CS/engineering decks - treat it like a figure (03):
one purpose, trimmed, readable.

Rules:
- **Fragile frames:** every frame containing verbatim/minted/listings MUST
  be `[fragile]`. Forgetting this is the most common Beamer code failure.
- **Trim ruthlessly:** 8-14 lines max on a slide. Show the 5 lines that carry
  the idea; elide with a comment (`# ... data loading ...`). Full code ->
  appendix, repository link, or QR on the results slide.
- **Engine choice (record in DECK_CONFIG.yaml `code:`):**
  - `minted` (best highlighting, needs `-shell-escape` + pygments) - default
    when the toolchain allows it.
  - `listings` (no shell escape, plainer) - fallback for Overleaf/locked
    toolchains. Never mix both in one deck.
- Style: monospace at \footnotesize-\small, light BoxFill background via
  tcolorbox/listings style in the deck palette, line numbers OFF unless you
  will refer to lines ("line 7") - then on, and actually refer to them.
- Highlight the load-bearing lines (minted `highlightlines` / a box) and
  pair the code with its OUTPUT or effect beside/below it. Code with no
  visible consequence is decoration.
- No screenshots of code or IDEs. Ever. (Dark editor screenshots clash with
  the deck, scale badly, and cannot be searched or fixed.)
- Pseudocode for algorithms: `algorithm2e`/`algpseudocode`, numbered lines,
  inputs/outputs stated - preferred over real code when the audience is
  mixed or the point is the method, not the implementation.
Snippet: `assets/code-media/code-slides.tex`.

## Animation (builds, overlays, animated plots)
- Beamer overlays (\pause, \only, \onslide) for genuine build-up only
  (see 03/07). Each overlay state must be a complete, honest picture -
  never a state that would be wrong if the talk stopped there.
- Animated data (GIF/video of a simulation, rotating structure, training
  curves evolving): PDF support is unreliable across presenters/viewers.
  Default pattern: **poster frame in the PDF + the animation as a separate
  file + a link/QR**, OR present from the HTML/video file at that slide.
  Test in the actual presenting software before the talk.
- The `animate` package can embed frame sequences in PDF for Acrobat -
  use only when the presenting machine/viewer is known to be Acrobat.

## Video
- Never rely on embedded PDF video for a conference talk. Use: a still
  (poster frame, labelled with duration) on the slide, the video file
  alongside the deck with the SAME slide number in its filename
  (`slide07-demo.mp4`), and a tested plan to play it (presenter view /
  separate player). Record this in the speaker notes for that slide.
- Caption videos on the slide itself (what it shows, what to watch for) -
  the audience should know what they are looking at before it plays.

## Interactive / live demos
- A live demo needs a recorded fallback (above) and a "if this fails" slide
  path written in the notes. Budget demo time at 2x the rehearsed time.
- QR codes / links: short URL + QR generated from it, tested, pointing to
  a stable page (paper, code, data) - never to a localhost or expiring link.
