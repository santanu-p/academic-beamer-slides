# Academic Beamer Slides - compact shim

Build academic LaTeX Beamer decks (seminars, defences, journal clubs,
lectures) with this method. Full skill: see SKILL.md in the
academic-beamer-slides package; load its references on demand.

## Non-negotiables
- Index sources first (CONTENT_INDEX.md), plan slides against source IDs
  (SLIDE_PLAN.md), then write LaTeX. Every number traces to the index.
- Assertion titles (claims, not topic labels). One idea per slide.
- White-background palettes only: royal (default), plum, forest, coral.
  Accent colours are graphics-only, never text (contrast, ref 18).
- Figures carry the argument: plots read the actual data file, never
  hard-coded coordinates; comparisons are drawn as figures (log-scale
  bars when ratios are large), not floating big numbers.
- Equations get eq plates / theorem boxes, not generic cards.
- Content fills 65-85% of each frame; beamer clips overflow SILENTLY -
  verify on rendered pages (contact sheet), never from source alone.
- Anti-slop writing: measured numbers only as stats, noun-phrase labels,
  no template phrases ("carry the story", "the honest accounting"),
  takeaways must contain a number, a named comparison, or a decision.
- Honest limitations slide in every research deck; claim verbs match
  evidence strength (correlation is not causation).
- Speaker notes on every content slide, each ending with a Time: Ns
  marker; total must fit the talk budget.
- QA before delivery: compile clean, run the package's check_deck.py
  (score >= 90 to deliver), inspect every rendered page.

## Workflow (summary)
Intake (audience, minutes, field, branding, deliverables) -> index ->
plan -> design (palette, layout patterns) -> build -> compile -> five
QA passes (rhetoric, visual, audience fit, LaTeX, integrity & access)
-> deliver PDF + source (+ notes PDF / handout per config).
