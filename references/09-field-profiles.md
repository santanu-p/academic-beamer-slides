# 09 - Field Profiles

Pick ONE primary profile in `DECK_CONFIG.yaml` at triage. If the work is
interdisciplinary, pick the audience's home field as primary and borrow the
marked elements from the secondary profile. Profiles override the generic
defaults in references 02/03/07 for their field.

## A. Physics & Mathematics (incl. theoretical / mathematical sciences)
- Equations: central. Governing eq -> approximations -> limiting cases.
  Number equations you return to; notation slide in appendix is expected.
- Plots: line/scatter with fits, residuals panel under main fits, log scales
  labelled as such, phase diagrams drawn correctly (see TikZ check, 05).
- Tables: parameter tables, comparison of analytic vs numeric vs experiment.
- Citations: numeric, journal abbreviations standard (APS style for physics).
- Talk culture: blackboard-style derivation questions in Q&A - appendix
  derivations are not optional for expert talks.
- Pitfalls: unitless axes, missing factors/regimes, plots without theory curve.

## B. Computer Science & Engineering
- Equations: complexity, objectives/losses; less derivation, more algorithm.
- Signature slides: architecture/pipeline TikZ, algorithm pseudocode,
  benchmark tables + scaling plots, ablation results, failure cases.
- Plots: scaling curves (log-log where honest), grouped comparisons with CI,
  confusion/ROC only with class context. Always state hardware, dataset,
  splits, seeds/variance for experiments.
- Tables: benchmarks shell-first (04); bold ONLY the best per column-metric,
  footnote the test conditions.
- Citations: numeric (IEEE/ACM flavour), venue + year matters more than journal.
- Pitfalls: cherry-picked baselines, no variance, screenshots of code/IDE.

## C. Biology & Medicine
- Equations: rare in main deck; models as diagrams + one relationship at most.
- Signature slides: experimental design schematic, representative image +
  quantification pair (never image alone), dose/time curves, CONSORT-like flow.
- Plots: show individual data points (n is small - never bar-only), state n,
  test used, and exact p / effect size in caption or stats box.
- Images: scale bars, staining/channel labels, ethics/consent where relevant.
- Citations: author-year common (or Vancouver numeric in clinical venues).
- Pitfalls: representative image with no quantification, significance stars
  with no test named, cropped blots without disclosure.

## D. Chemistry & Materials
- Signature slides: synthesis scheme (TikZ/chemfig-style), spectra with
  assigned peaks, structure-property plots, characterisation panel grid.
- Plots: spectra labelled with peak assignments, axes in standard units
  (cm-1, ppm, 2-theta...), baselines honest, no smoothing that invents peaks.
- Tables: compound/sample properties, yields/conditions - conditions column
  is mandatory, a yield without conditions is meaningless.
- Pitfalls: unassigned spectra, structure images at low resolution.

## E. Economics & Social Sciences
- Signature slides: research question + identification strategy diagram,
  descriptive stats table, main regression table (translated - see below),
  robustness appendix.
- Regression tables on slides: NEVER paste the raw 40-row output. Show the
  2-4 coefficients that decide the conclusion, SEs, and a plain-language effect
  size ("a 1 SD rise in X -> 0.3 SD rise in Y"). Full table -> appendix.
- Plots: coefficient plots beat regression tables for the main deck.
- Citations: author-year is the norm.
- Pitfalls: causality language stronger than the identification, tiny fonts
  to fit a journal table onto a slide.

## F. Humanities & Law
- Signature slides: text/artefact first - quotation, image, document - with
  analysis built around it; timeline and argument map TikZ.
- Equations: none. Structure is argument, evidence, counter-argument, reply.
- Typography: serif accent for quotations/titles is welcome here (see 06).
- Citations: author-year or footnote style per venue; primary sources cited
  with archive/edition precision.
- Pitfalls: slides as essay paragraphs, images used as decoration not evidence.

## G. Thermodynamic Computing / Physics x CS (interdisciplinary)
For work spanning statistical physics and computing hardware (e.g. p-bits,
Boltzmann sampling, energy-based models, Landauer-limit arguments):
- Primary = Physics (A), borrow signature slides from CS (B).
- Every deck needs: the physics principle (distribution / energy landscape /
  Langevin dynamics) as a diagram + equation with gloss, the hardware or
  simulation realisation, and an honest comparison table vs digital /
  quantum / neuromorphic on the SAME task and metric.
- Energy claims: always state what is counted (device only vs system, ADC/
  control overhead) - this audience will ask. Put the accounting boundary
  in a Warning box, not a footnote.
- Plots: energy-vs-accuracy or time-to-solution scaling, distributions not
  just means (sampling quality IS the claim), temperature/ noise dependence.
- Pitfalls: comparing a sampler's device energy to a GPU's system energy,
  Landauer invoked without the erasure protocol it assumes.

## Recording the choice
In DECK_CONFIG.yaml: `field_profile`, `secondary_profile`, and any profile
rule you deliberately broke + why. Examiners forgive a stated exception;
they do not forgive an unnoticed one.
