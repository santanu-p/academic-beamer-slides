# 07 - Equations and Theory Depth

Equations are credibility in expert rooms and a barrier in general rooms.
Calibrate by audience (see 02), never by your own comfort.

## Expert / researcher decks

- Include the governing equations, key approximations, and the derivation
  steps the argument depends on. Full derivations -> appendix backup slides,
  cross-referenced from the main slide ("derivation: Appendix B").
- Every key equation gets: (1) a one-line gloss in plain language under it,
  (2) symbols defined on the same slide (or a notation box on first use),
  (3) the regime where it holds - assumptions and limits stated, not implied.
- Number only equations you refer back to (`\label`/`\eqref` discipline in
  talk form: "(3)"), highlight the term under discussion with Accent
  (`\textcolor` or a TikZ/boxed highlight), never recolour whole equations.
- Build derivations with overlays line-by-line ONLY when the build is the
  teaching point; otherwise show the start, the key step, and the result,
  with the rest in the appendix.
- Dimensional / limiting-case sanity: if you show a final expression, be
  ready (in speaker notes) with its units, a known limit, and a special case.

## Mixed academic decks

- Core equation per major section, maximum. Intuition / diagram FIRST,
  equation second, gloss always.
- Replace derivation with "what goes in, what comes out, what it predicts"
  - a TikZ input->box->output rendering of the equation often teaches more.

## General audience decks

- No derivations. At most ONE iconic equation, presented as an artefact
  ("this one line predicts..."), with every symbol translated into words
  beside it.
- Replace formalism with: analogy (labelled as analogy), orders of
  magnitude, a concrete example with real numbers, and a visual.
- Success test: a listener can retell the idea at dinner without any maths.
  If they need the equation to retell it, the slide failed for this audience.

## Formatting rules (all audiences)

- Display math centred, with vertical breathing room; never inline a
  load-bearing equation inside a bullet paragraph.
- Consistent notation across the whole deck and matching the source papers /
  the field's convention. Keep a notation slide in the appendix for
  symbol-heavy talks.
- Use `amsmath`/`amssymb`, `\displaystyle` judiciously, aligned environments
  for multi-line work, and siunitx for numbers with units everywhere -
  in equations, tables, and text alike.
