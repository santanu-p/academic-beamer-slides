# 02 - Audience and Narrative

Academic talks differ from corporate/awareness talks: the audience is there
to judge and learn the evidence, not to be sold. The story is a question
answered by evidence.

## The two-video structure (Northwestern CLIMB, 10-15 min scientific talk)

These videos are the canonical structure this skill encodes:

- Part 1 - Introduction: https://www.youtube.com/watch?v=kBfEvppvIvg
- Part 2 - Body: https://www.youtube.com/watch?v=-qkEGKWMHeg

### Part 1 - Introduction: funnel + mystery box

1. Start broad enough that the whole room is with you: the field, why it
   matters, in plain terms.
2. Narrow through the key prior results - only those needed to follow YOUR
   question. Summarise background with a model/concept slide, not a
   literature dump.
3. Land on a single, precise question / gap - the "mystery box". Make its
   centrality unmissable: dedicate a slide (or a boxed statement) to it.
4. Promise the route: one roadmap line/slide - what evidence will answer it.

Introduction budget: ~20% of the talk (2-3 slides in a 10-15 min talk).
Do not assume experts, do not front-load methods detail.

### Part 2 - Body and close

Work out the RESULTS first when planning, then choose which methods and
background the results actually require.

1. **Design / Methods:** the logic of the approach and the principle of the
   technique - enough to judge the data, no protocol trivia. A workflow /
   TikZ schematic usually beats text here.
2. **Data / Results:** observations, presented in logical sequence, each
   slide building on the last, each title stating the conclusion to draw
   from that slide. Interpret as you go; flag strengths AND weaknesses.
3. **Synthesis:** restate the question, answer it with the evidence, say what
   changed in the field's picture.
4. **Conclusions / Takeaways:** 1 slide, the main messages only, plus outlook.
   Then acknowledgements and references. Leave time for questions.

A 10-minute talk is NOT a 30-minute talk spoken fast. Cut scope, not speed.

## Audience calibration matrix

| Dimension | Professors / researchers | Mixed academic / journal club | General / interdisciplinary |
|---|---|---|---|
| Equations | Full, with derivations in appendix | Core only, intuition first | 0 derivations; <=1 iconic equation |
| Jargon | Field-standard, undefined OK for core terms | Define on first use | Define everything, prefer plain words |
| Methods | Detailed, assumptions challenged | Logic + principle | What it does, why it is clever - as a picture |
| Figures | Raw-quality data, error bars, stats | Cleaned, annotated | Striking, minimal axes talk, big labels |
| Pace | Dense is tolerated | Moderate | Slow, fewer slides, more story |
| Goal | Convince + invite critique | Teach + convince | Attract, orient, inspire |
| Appendix | Heavy: robustness, proofs | Medium | Light: glossary, further reading |
| Failure mode to avoid | Hand-waving, missing caveats | Assuming too much background | Formula fear, jargon wall |

When the audience is unknown, default to Mixed and put expert material in
the appendix - you can dive deeper in Q&A, you cannot un-bore a lost room.

## Slide budgets by duration (content slides, excl. title/refs/appendix)

| Talk | Slides | Intro | Methods | Results | Synthesis+Close |
|---|---|---|---|---|---|
| 5 min (flash) | 5-6 | 1 | 1 | 2-3 | 1 |
| 10-15 min | 12-16 | 2-3 | 2-3 | 5-7 | 2 |
| 20-30 min (seminar) | 20-28 | 3-4 | 3-5 | 9-13 | 3 |
| 45-60 min (lecture/colloquium) | 35-50 | 4-6 | 5-8 | 15-22 | 4-6 + breaks in structure |
| Thesis defence | 25-40 | context + question | full | full + limitations | contributions, outlook |

Rule of thumb: ~1 slide per minute is a ceiling, not a target. Data slides
need 60-90 seconds; a title/divider slide needs 10.

## Narrative checks before building

- [ ] Can I state the central question in one sentence?
- [ ] Do the assertion titles, read alone, form that argument?
- [ ] Does every results slide answer "so what?" in its title or takeaway box?
- [ ] Is the opening question visibly answered on the conclusions slide
      (use the same wording)?
- [ ] Is there exactly one slide a listener would photograph as "the point"?

## Anti-slop writing rules (v1.9 - human review, benchmark iteration-3)

The iteration-3 decks passed every structural assertion and still read as
AI-generated. The tells are in the microcopy, not the layout. Rules:

- **Stat labels are noun phrases, not sentence fragments.** A `\bigstat`
  label names the quantity and its condition: "p-bit array, ±0.4 µs" -
  never a clause like "the shared target both times are measured at".
  If a label needs a verb, it is not a label; move it to a sentence line
  under the stats.
- **A stat must be a measured number.** Targets, thresholds, and conditions
  (KL < 0.02, 16 spins, n = 5) are not results - never set them in stat
  type. State them once, in a plain line: "Both are times to reach
  KL < 0.02 on the 16-spin system."
- **Banned template phrases** (deck-wide, including box titles and notes):
  "carry the story", "the honest accounting", "earns its keep", "at a
  fraction of the cost/time", "the point is simple", "it is worth noting",
  "in a nutshell". Box titles name the content ("Result", "Caveat",
  "Assumption") or are dropped - never "So what" / "Takeaway" theatre on
  every slide.
- **Every takeaway sentence must contain a number, a comparison to a named
  baseline, or a decision.** If it contains none, delete the box; the
  slide title already carries the claim.
- **Vary the syntax.** If three consecutive titles have the same shape
  ("X does Y - and Z"), rewrite two of them. Uniform rhythm is the
  strongest AI tell in a deck.
- **Read-aloud test:** read each slide's text aloud once. Anything you
  would not say to a colleague in a corridor gets rewritten in the words
  you would actually use. Prefer the source paper's own phrasing for
  technical claims over freshly generated paraphrase.
- **Uncertainty placement:** the ± belongs with its number, in the label,
  at readable size - not as a footnote and not stripped for tidiness.
