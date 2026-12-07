# 15 - Multi-User Profiles: Nothing Personal Is Baked Into the Skill

This skill is used by MANY different people - students, professors,
researchers, whole labs - on different agents and machines. Therefore:

**The skill package ships with zero personal data.** No user's name,
institution, logo, colours, exemplar deck, bibliography habit, or
deliverable preference is a skill-level default. Everything variable is a
**per-user input**, captured in a user profile, and applied per project.

## What varies by user (ALL of references 09-14 are user-dependent)

| Axis | Examples of variation |
|---|---|
| Field profile | a physicist, a clinician, and an economist need different decks (09) |
| Institution branding | different university, lab, or conference per user - and the same user may have two (university + conference) (10) |
| Bibliography style | journal/venue and field norms differ; some users have house styles (11) |
| Deliverables | one user wants PDF only, another needs handouts for teaching (12) |
| Exemplar / taste | each user's admired deck and aesthetic differ (13) |
| Code & media | only some users present code, video, or live demos (14) |
| Practicalities | language, paper size (A4/Letter), fonts installed, Overleaf vs local TeX, accessibility needs |

## The user profile

One profile per user (optionally: one per user x institution). Created from
`assets/USER_PROFILE.template.yaml` at first use, stored with THAT user's
projects - never inside the shared skill folder:

```
<user's workspace>/profiles/<user-slug>/
  USER_PROFILE.yaml     field, institution(s), bib style, deliverables,
                        exemplar(s), code/media, language, paper, fonts
  branding/<institution-slug>/   BRANDING.md + logo files (user-supplied)
  exemplars/                     EXEMPLAR_ANALYSIS.md files
```

A single user with two affiliations keeps two branding sub-profiles and
picks one per deck. A lab may keep a shared lab profile - only if the lab
itself maintains it; the agent never merges individuals' profiles into one.

## Resolution order (per deck, highest wins)

1. **Explicit instruction for this deck** ("author-year this time", "no logo")
2. **This project's `DECK_CONFIG.yaml`** (snapshots the choices for the deck)
3. **The active user profile** (`USER_PROFILE.yaml`)
4. **Field-profile defaults** (references/09, 11)
5. **Skill defaults** (royal palette, numeric BibLaTeX, PDF+source+notes)

`DECK_CONFIG.yaml` records WHICH profile + branding sub-profile were used
(`user_profile:`, `branding.profile:`), so a deck is reproducible by its
owner and meaningless to copy without its profile assets.

## Isolation rules - cross-user contamination is a defect

- NEVER apply User A's logo, institution colours, exemplar style, `.bib`
  style, or deliverable set to User B's deck - even on the same machine /
  shared skill installation.
- When the user changes (new session, new name, new institution named),
  re-run profile intake; do not silently continue with the previous profile.
- Logos, exemplar PDFs, and house templates are the supplying user's
  assets: use them only for that user's decks, never redistribute them,
  never include them in the shared skill package or in another user's
  source bundle.
- If no profile exists and the user does not want to answer intake
  questions, proceed on skill defaults and SAY which defaults were used -
  do not invent an institution, a logo, or a "house style" for them.
- Group/lab decks: the profile used is the one the presenting author (or
  lab) designates; co-authors' personal profiles do not blend automatically.

## Intake script (first use by a new user, ~1 minute)

Ask once, in one batch, allowing "skip / use defaults" for every item:
field, institution(s) + logo/brand files if any, bibliography style or
venue, usual deliverables, an admired deck if any, code/video needs,
language + paper size. Save answers to their USER_PROFILE.yaml and confirm
what was saved and where. On later decks, confirm only what changed.
