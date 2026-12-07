# 17 - Timing, Rehearsal, and the Question Appendix

## Time markers are part of the build
Every content slide's speaker note ends with `Time: Ns` - the seconds
that slide may take in delivery. Budgets: title/context 30-60s, standard
content 60-75s, hero figure 75-90s, divider 10s (say the teaser, move
on). A slide budgeted over 90s is two slides wearing one title.

Run `scripts/time_deck.py <deck-dir>` before delivery: it sums the
markers, flags over-90s slides and missing markers, and compares the
total with the DECK_CONFIG minutes. Over budget means cut a slide, not
talk faster.

## Rehearsal protocol (one pass, timed)
1. Present aloud, timer running, notes visible. Mark where you stumbled
   - a stumble is a slide defect, not a speaker defect: rewrite the note
   or split the slide.
2. If a figure needs more than ~20 seconds of pointing to explain, it
   needs a reading guide in the right rail (Pattern B) or staged builds.
3. Re-time after fixes. The deck is done when the full run lands within
   ±10% of budget twice.

## The question appendix
Examiners and seminar audiences ask predictable questions. Build 2-4
appendix slides, one per anticipated hard question, each carrying the
figure or derivation that answers it:
- the derivation you skipped (full steps),
- the robustness check you didn't show,
- the comparison the audience will demand (with the accounting boundary
  stated),
- the failure case / where the method breaks.
Label them A1, A2... and hyperlink-named from the main deck ("backup:
A2") in the relevant note. An answered-from-appendix question is the
highest-status moment a seminar talk can have.
