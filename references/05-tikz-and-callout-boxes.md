# 05 - Callout Boxes and TikZ

Boxes and diagrams are how academic slides guide the eye. Use them on most
content slides - deliberately, in a small visual vocabulary.

## Callout boxes (tcolorbox) - vary by function, not by mood

Define these ONCE in the preamble (template provides them) and reuse:

| Box | Job | Design signal (v1.10 - distinct treatments, not recolours) |
|---|---|---|
| Key Idea | The concept the slide exists to plant | **Title BAND**: full-width Primary band, white bold title, pale Primary tint body |
| Definition | Precise term, notation | **Rail**: 3pt Primary left rule, white body, no frame, smaller text |
| Equation Spotlight | The load-bearing equation + gloss | **Eq plate** (v1.13): graph-paper grid interior like a notebook page, thin frame, Accent equation-number chip top-right - an equation gets a *mathematical* area, not a generic card |
| Theorem / Proposition | A stated result, lemma, claim | **Theorem box** (v1.13): sharp corners, Primary frame, Accent top rule, italic body, bold roman header ("Proposition.") - textbook style |
| Result / Takeaway | What the evidence showed | **Rail on tint**: 3pt Accent left rule, pale Accent tint, no frame |
| Warning / Limitation | Caveat, assumption, failure case | **Alert BAND**: full-width Alert band, white bold title, pale alert tint body |
| Question / Mystery | The opening question, discussion prompt | **Chip**: small rounded Accent chip title overlapping the top border, thin Muted frame |

The six treatments must be visually distinguishable at thumbnail size -
if two boxes on the contact sheet look like the same box recoloured, the
design has failed. Never use two BAND boxes on one slide (two full-width
coloured strips fight); pair a band with a rail or a card instead.

Rules:
- Max 1-2 boxes per slide; a slide of only boxes has no hierarchy.
- Box titles are short assertions/labels (2-5 words), body is 1-3 lines.
  If the body needs 6 lines, it is not a box - it is a slide.
- Keep padding, corner radius, and title style consistent across the deck.
  Variety comes from the 6 functional designs above, not ad-hoc styling.
- Never put a full data table or primary plot inside a callout box.

Minimal pattern:

```latex
\begin{keybox}[title=Key idea]
  Superconductivity appears only when the lattice distortion is suppressed -
  pressure removes the distortion first, then $T_c$ rises.
\end{keybox}
```

## TikZ - attractive, and scientifically correct

TikZ is favoured because a good diagram teaches faster than text. It is also
where agents most often draw nonsense. Apply a science/logic pass:

### Design rules
- Reusable styles in the preamble (`box`, `resultbox`, `arrow`, `label`...),
  never repeated inline styling.
- `positioning` library (`right=of`, `below=of`), uniform node sizes via
  fixed `text width` + `minimum height` for nodes in the same diagram.
- Flow reads left->right or top->bottom. Max ~7 nodes per diagram; split or
  layer beyond that. Group with backgrounds/fit only when grouping means
  something.
- Muted colour for annotations, Primary for structure, Accent ONLY for the
  outcome/result node.
- No arrows through boxes, no arrowheads touching text, no decorative arrows.

### Science / math / logic check (mandatory, after compiling)
- [ ] Every arrow has a meaning: time, causality, data flow, transformation,
      or dependency - and the direction is correct.
- [ ] Node labels match the terms/notation used in equations and text
      (same symbols, same subscripts).
- [ ] Geometry / proportions do not lie: angles, lengths, phase boundaries,
      axes in the diagram are schematic ONLY if labelled "not to scale" or
      obviously schematic; otherwise draw them correctly.
- [ ] Feedback loops actually loop; parallel paths are actually parallel
      processes; a stage drawn before another really precedes it.
- [ ] Units and conditions on the diagram match the experiment described.

### Common TikZ uses in academic decks
Method workflow, experimental setup schematic, model/system diagram,
timeline, concept map / theory framework, geometry of a derivation,
decision tree for methods choice, layered architecture of a theory/model.

Always render and LOOK: text fits on its lines, boxes align, arrows connect
to the intended nodes, nothing overlaps. A TikZ that compiles can still be
visually and scientifically wrong.

## Two reusable components (v1.15 - copy, then adapt the numbers)

**Scale ladder** - for "orders of magnitude apart" slides. Bars on a log
axis with whiskers and end labels; positions are log10(value/unit). This
replaces any row of floating big numbers (see references/06, Pattern C).

```latex
\begin{tikzpicture}[x=3.6cm,y=1cm]
  \node[anchor=west,font=\small] at (0,3.02) {Method A};
  \fill[Primary] (0,2.42) rectangle (0.49,2.86);          % log10(3.1)=0.49
  \draw[Ink,line width=0.8pt] (0.43,2.64) -- (0.54,2.64); % whisker = the ±
  \node[anchor=west,font=\bfseries,text=Primary] at (0.60,2.64) {3.1 $\pm$ 0.4};
  \node[anchor=west,font=\small] at (0,1.78) {Method B};
  \fill[Muted] (0,1.18) rectangle (2.38,1.62);            % log10(240)=2.38
  \node[anchor=west,font=\bfseries] at (2.49,1.40) {240 $\pm$ 30};
  \draw[Muted,line width=0.6pt] (0,0.78) -- (2.6,0.78);   % shared axis
  \foreach \x/\lab in {0/1,1/10,2/100}{
    \draw[Muted] (\x,0.78) -- (\x,0.68);
    \node[below=1pt,font=\footnotesize,text=Muted] at (\x,0.68) {\lab};}
\end{tikzpicture}
```
Layout discipline learned the hard way: labels ABOVE their bar, axis
BELOW all bars, caption under the axis - any other arrangement collides.

**Timeline** - for history / development slides. One axis, dated nodes,
alternating labels only when crowded:

```latex
\begin{tikzpicture}[x=1.55cm,y=1cm]
  \draw[Primary,line width=1.2pt] (0,0) -- (7.4,0);
  \foreach \x/\yr/\ev in {0/1961/Landauer,2/1973/Bennett,4.4/2011/Koomey,7/2019/Camsari}{
    \fill[Accent] (\x,0) circle (2.2pt);
    \node[above=3pt,font=\bfseries\small,text=Primary] at (\x,0) {\yr};
    \node[below=3pt,font=\footnotesize] at (\x,0) {\ev};}
\end{tikzpicture}
```
Four to six nodes maximum; a timeline with twelve is a table in disguise.
