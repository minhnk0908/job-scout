# Verification checklist (4C) — job-scout

Run before delivering the dashboard.

## Correctness
- [ ] Every job has a real, clickable `url` (no placeholder / 404).
- [ ] `fit_score` matches the rubric — spot-check 3: do high scores really fit title+industry+level?
- [ ] Dealbreaker-hit jobs are capped ≤40 with a red flag.
- [ ] Each pitch traces to real `cv_evidence` — no invented achievements.

## Completeness
- [ ] Scanned ≥2 sources (LinkedIn guest API + ≥1 more).
- [ ] Paginated where volume was requested (not just first 10 per keyword).
- [ ] New jobs written to `seen.json`; already-seen ones excluded.
- [ ] Each job has: title, company, location, url, source, fit_score, rationale, pitch(3).

## Context-fit
- [ ] Only jobs matching the profile's target roles + industries (no unrelated spam ranked high).
- [ ] Used the applicant's personal accounts only; output stays in the configured local dir.
- [ ] JD-verified vs card-level clearly marked; ratio stated on delivery.

## Consequence
- [ ] Delivered with a clickable link + absolute path.
- [ ] If few jobs found (<5), say why (source blocked? criteria too narrow?) — don't fake completeness.
- [ ] No targeted company names leaked to shared logs/memory.
