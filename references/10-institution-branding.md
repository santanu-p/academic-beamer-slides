# 10 - Institution Branding

Branding is a constraint system, not decoration. Priority order when rules
conflict: **mandated institutional template > venue requirements > this
skill's design system > personal taste.** Record the outcome in
DECK_CONFIG.yaml (`branding:` block) and in `assets/branding/BRANDING.md`.

**Per-user (see references/15):** branding belongs to the individual user
who supplied it. Different users of this skill have different institutions;
the same user may have several (university, lab, conference). Store each as
a named branding sub-profile under THAT user's `profiles/<user>/branding/
<institution-slug>/`, select one per deck in DECK_CONFIG.yaml, and never
apply one user's branding to another user's deck.

## Intake (Step 0 additions)
Ask / collect once, store, reuse for every deck for that institution:
- Institution + department name exactly as it should appear (short + long).
- Logo files (vector PDF/SVG/EPS preferred; PNG >=1000px wide otherwise).
  Light + dark versions if they exist. Never redraw or recolour a logo,
  never stretch it, never put it on a clashing background.
- Official colours (hex/Pantone from the brand guide - not eyedropped from
  a website screenshot if a guide exists).
- Mandated template, if any (.tex theme, PowerPoint master the venue wants
  mirrored, conference template). If mandated, use it and apply this skill
  only to content, plots, tables, and boxes INSIDE it - say so to the user.
- Required footer/disclaimer/funding lines, grant numbers, ethics statements.

## Applying branding without breaking the design
1. Sample the institution's main colour as `Primary`. Complete the palette
   by analogy to the closest of the four approved palettes in reference 06 (derive Accent/Muted/
   BoxFill that harmonise; keep Ink/Paper for readability). Show the user
   the derived palette once, in the slide plan.
2. Logo placement: title slide (top corner or bottom band, generous clear
   space = height of the logo's tallest letter around it) + small version
   on section dividers OR footline - not on every content slide (that is
   the #1 amateur branding tell). If the institution REQUIRES a logo on
   every slide, use the footline, small, Muted-tinted where allowed.
3. Co-branding (two institutions / conference + university): equal visual
   weight, separated by space or a thin rule, order by the user's role -
   ask if unclear, never guess precedence.
4. Type: if the institution mandates a font, use it for titles at least;
   otherwise the skill's font system (06) stands.

## Files
```
assets/branding/
  BRANDING.md          (filled template: names, colours, logo rules, mandates)
  logo.pdf / logo.png  (as supplied by the user - never generated)
  branding.tex         (snippet: \definecolor from brand + \logo commands)
```
Start from `assets/branding/branding.template.tex` and
`assets/branding/BRANDING.template.md` in this skill.

## QA additions
- [ ] Institution name spelled exactly as in BRANDING.md on title + footer
- [ ] Logo undistorted, correct version for the background, clear space kept
- [ ] Primary colour matches the brand guide hex exactly
- [ ] Any mandated element present; any skill rule overridden is recorded
