# 13 - Exemplar Deck Analysis ("a deck you admire")

One admired deck is worth ten pages of rules. This workflow turns it into a
reusable style profile - WITHOUT copying its content, data, or text.

## Intake
Taste is per-user (see references/15): each user's admired deck lives in
THEIR profile (`profiles/<user>/exemplars/`), is never a skill default, and
is never applied to another user's deck.
At triage, ask once: *"Is there a deck (yours, a colleague's with permission,
or a public talk) whose look you want this one to feel like?"*
- If yes: get the PDF (or screenshots/link), and what specifically they like
  (colours? calmness? the figure style? the title slides?) - taste is easier
  to point at than describe.
- If no: proceed with the design system (06). Do not ask twice.

## Analysis - fill assets/EXEMPLAR_ANALYSIS.template.md
Render the exemplar's pages to images and measure, do not vibe:
1. **Palette:** sample the 5-7 real colours (titles, accent, background,
   box fill, plot series) as hex; note where each is used.
2. **Typography:** title/body font character (sans/serif, weight contrast),
   relative sizes (title:body ratio), alignment, line spacing feel.
3. **Layout grammar:** margins, title treatment, footer content, how figures
   are sized/placed, caption position, box usage, divider style.
4. **Density:** average words per content slide, elements per slide, white
   space fraction - the number that most often explains "it feels clean".
5. **Figure style:** palette match to deck, label style, legend use, panel
   conventions.
6. **What NOT to copy:** dated elements, accessibility failures (low
   contrast, tiny type), and anything content-specific.

## Applying it
- Convert findings into DECK_CONFIG.yaml (`exemplar:` block + palette/font
  overrides in the preamble). The result should read as "in the family of"
  the exemplar, adapted to THIS content and THIS institution's branding
  (branding outranks exemplar - see priority order in 10).
- Show the user a single test slide (title + one content slide) in the
  exemplar-derived style before building the whole deck, when the exemplar
  is a major departure from the defaults.
- Credit: if the exemplar is someone else's deck, style inspiration is
  fine; their slides, figures, and wording are NOT assets - they enter
  CONTENT_INDEX.md only as a style reference, never as a content source.

## Storage
Keep EXEMPLAR_ANALYSIS.md in the project; if the user admires decks from
the same source repeatedly, offer to promote the analysis into a named
house style in their branding folder.
