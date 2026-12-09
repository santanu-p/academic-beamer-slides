# 11 - Bibliography and Citations

Default engine: **BibLaTeX + biber** (not BibTeX) unless the venue/template
mandates otherwise. Record the choice in DECK_CONFIG.yaml (`bibliography:`).

## Style selection - by field profile (09), then venue

| Profile | Default style | On-slide short form | Notes |
|---|---|---|---|
| Physics & Maths | numeric, `phys` / APS-like | [12] or Author, Journal Year on claim slide | Journal abbreviations: APS standard (Phys. Rev. Lett.) |
| CS & Engineering | numeric, IEEE-like | [12] | Venue + year prominent (NeurIPS 2024) |
| Bio & Medicine | author-year (clinical: Vancouver numeric) | (Smith et al., 2023) | Full author list only on references slide if short |
| Chemistry/Materials | numeric, ACS-like | [12] | Journal abbreviations: CAS standard |
| Econ / Social Sci | author-year | (Smith & Lee, 2023) | Working papers marked as such |
| Humanities / Law | author-year or footnote | Author (Year) in text | Edition/archive precision for primary sources |

If the venue gives a style, the venue wins. If the user has a house `.bst`/
`.cbx`, use it untouched and note it in the config.

## Slide citation rules (different from papers)
1. Cite ON the slide where the claim/figure appears - a references slide at
   the end does not rescue an unattributed claim on slide 4.
2. Short form on content slides: `[S04]` index IDs are for planning; the
   AUDIENCE sees the real short citation - (Author, Year) or [n] - plus, for
   reproduced figures, "Reproduced from Author et al., Journal (Year)" in
   the caption, with permissions/rights as recorded in CONTENT_INDEX.md.
3. References slide(s): full entries, readable - two columns at
   \footnotesize if >8 entries, split across 2 slides if >14. Never \tiny,
   never read aloud, never apologise for them.
4. DOIs/links: include DOI for the 3-5 most important references (or a final
   "paper & code" slide with QR/link for your own work). Do not hyperlink
   every entry into visual noise.
5. Your own prior work is cited like anyone else's. Preprints are labelled
   "preprint, arXiv:..." - never dressed as peer-reviewed.

## Setup (uncomment in slides.tex/main.tex when citing from refs.bib)

```latex
\usepackage[backend=biber,style=numeric,sorting=none,maxbibnames=6,giveninits=true]{biblatex}
\addbibresource{refs.bib}
% author-year variant: style=authoryear, and \parencite on slides
% References slide:
\begin{frame}[allowframebreaks]{References}
  \footnotesize\printbibliography[heading=none]
\end{frame}
```
Compile sequence: `xelatex -> biber -> xelatex -> xelatex` (`build_deck.py` runs `biber` when `.bcf` exists, or `bibtex` automatically when `.aux` emits `\bibdata{...}` without `.bcf`, e.g., `natbib` or `backend=bibtex` where `biber` cannot run).

## .bib hygiene
- One entry per indexed source; citekey = FirstAuthorYearWord (Smith2024Tc).
- Fill DOI, journal/booktitle, year, pages - an entry with missing fields is
  a planning bug; `check_deck.py` warns on entries missing `year` and cross-checks `\cite` keys both ways.
- Journal abbreviations consistent within the deck (all abbreviated or all
  full, per the style table above) - never mixed.
- Start from `assets/sample-refs.bib`.
