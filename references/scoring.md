# Fit scoring — 6-dimension MECE rubric

Score each job with **reasoning** (not keyword matching). Read `jd_text` + `profile.json`, score each dimension,
weight-sum to `fit_score` 0-100.

| # | Dimension | Weight | What to judge |
|---|---|---|---|
| 1 | **Title/Role fit** | 25 | Does the role match `target_titles`? Leadership/target function = full; IC/junior when seeking leadership = low |
| 2 | **Seniority** | 15 | JD level vs candidate's years + span of control. Under-level penalize hard; far over-level penalize mildly |
| 3 | **Skill overlap** | 20 | How many `must_have_skills` genuinely appear in the JD (substance, not buzzwords) |
| 4 | **Industry** | 15 | In `industries` = full; adjacent = half; far off = 0 |
| 5 | **Location/remote** | 15 | In `locations` = full; remote-ok = full; foreign with no remote = 0 |
| 6 | **Comp/company signal** | 10 | Salary vs band (if known), funding/scale, brand value for the CV. Unknown → neutral 6/10 |

`fit_score = Σ(dimension points)`. Bands: ≥80 strong · 65–79 worth a look · <65 stretch/weak.
**Dealbreaker**: if a job hits any `dealbreakers`, cap `fit_score` ≤ 40 and record it in `red_flags`.

## rationale (1-2 sentences)
State plainly why that score — which dimensions lifted it, which dragged it.

## red_flags
Real warnings only (never fabricated): vague JD, unclear funding, unusually low pay, industry mismatch,
title/level inconsistency, long commute, gender/age-restrictive wording, etc.

## pitch — "Why you" (3 bullets, REQUIRED)
Map `cv_evidence` to exactly what the JD needs — one JD need ↔ one CV proof per bullet. Specific, quantified,
paste-ready into a cover note. Every bullet must trace back to a real line in `cv_evidence` — do not invent
achievements. Avoid filler ("passionate", "team player").

## Two-tier depth
- **JD-verified**: full JD fetched → accurate score + tailored pitch. Use for top jobs / ones to apply soon.
- **Card-level** (for volume, e.g. reaching 100 jobs): score from title+company+industry+location only.
  **Prefix `[Card-level]` in `rationale`** + red-flag "JD not read". Pitch is generic-by-function; never let
  card-level masquerade as JD-verified. State the ratio (e.g. "25 JD-verified / 75 card-level") on delivery.

## Optional extension (off by default)
This skill stops at pitch. If a user wants per-job tailored CVs/cover letters, that's a separate step — build it
only on request, and always have the applicant review auto-generated documents before sending.
