# Contributing

Thanks for helping make academic slides less painful. This project is
developed **eval-first**: most changes here exist because a benchmark run
or a human review found a defect. Contributions that follow the same loop
are the ones that land.

## The loop
1. **Reproduce or specify.** A change starts from an observed failure: a
   benchmark deck that clipped, a phrase that read as generated, a number
   that drifted from its data file. Open an issue with the rendered page,
   not just the source - beamer fails silently, so screenshots are
   evidence and source is hearsay.
2. **Fix at the right layer.** Wording rules go in references; reusable
   mechanics go in `scripts/` or the template; one-line lessons go in
   SKILL.md's Gotchas. A fix that only patches one deck is not a fix.
3. **Add or update a test.** Script, template, and consistency fixes belong
   in `tests/` and `scripts/check_consistency.py` (`python -m pytest tests/ -v`).
   Prompt/deck regression evaluations are maintained alongside the
   development benchmark harness.
4. **Verify by rendering.** Compile a scaffold deck
   (`scripts/init_deck.py`) and any affected deck; run `check_deck.py` and
   `render_check.py`, and inspect the rendered pages. "It compiles" is not verification.

## Benchmarks & Tests
Run the repository consistency and script tests locally with:

```bash
python scripts/check_consistency.py
python -m pytest tests/ -v
```

The synthetic benchmark harness lives in the separate development
repository and grades rendered PDFs against identical briefs across clients
and model runs. Report negative results too - several entries in the
changelog began as "the skill did not help here."

## Style
- SKILL.md stays lean; detail belongs in `references/`, loaded on demand.
- Defaults over menus: state the choice the skill makes and when to
  override it.
- No per-user data in the package. Field, branding, bibliography, and
  exemplar choices are per-user inputs (references/15) - never commit a
  real institution's branding or a real user's profile.
- Numbers in examples must be internally consistent, and any "result"
  in a sample deck must be labelled as illustrative unless it comes from
  a cited source.

## Pull requests
Keep them focused: one defect or one feature per PR, with the rendered
before/after when visuals change, and the eval result when behaviour
changes. Update CHANGELOG.md under a new version heading and bump
`metadata.version` in SKILL.md.
