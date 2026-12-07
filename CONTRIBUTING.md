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
3. **Add or update an eval.** New rules should come with an assertion in
   `evals/evals.json` or a benchmark case under `evals/benchmark/` so the
   next regression is caught mechanically.
4. **Verify by rendering.** Compile a scaffold deck
   (`scripts/init_deck.py`) and any affected benchmark deck; inspect the
   rendered pages. "It compiles" is not verification.

## Benchmarks
The benchmark protocol lives in `evals/benchmark/` (task brief, source
pack, rubric, cross-client protocol in `CROSS_CLIENT.md`). When you run a
benchmark, keep the brief identical across configurations and grade from
the rendered PDFs. Report negative results too - several entries in the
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
