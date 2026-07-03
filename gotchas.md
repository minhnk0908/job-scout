# gotchas — job-scout

Read before running. Real failure modes.

## Privacy
- Job-hunting is sensitive. Use the applicant's PERSONAL LinkedIn/email only — never a work account/system.
- Keep output local (the configured `--out-dir`). Don't leak targeted company names to shared logs/memory.

## Crawl (browser-act stealth-extract) — verified approach
- **Best channel = LinkedIn guest API** (no login, no login-wall):
  - List: `stealth-extract "…/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=<kw>&location=<loc>&start=0"` → 10 jobs/page. Paginate `start=10,20…`.
  - Full JD: `stealth-extract "…/jobs-guest/jobs/api/jobPosting/<jobId>"`.
  - Do NOT extract `…/jobs/view/…` directly → login-wall, hangs.
- **macOS has no `timeout`** → wrapping `timeout 60 browser-act …` yields empty (command not found). Guard hangs with:
  `perl -e 'alarm 60; exec @ARGV' browser-act stealth-extract "<url>" --content-type markdown`
- **Keyword**: guest API treats it as a search string (no boolean). Title + sector cuts noise; bare titles pull manufacturing.
- Some boards (TopCV etc.) hard-block stealth-extract (Cloudflare) even with proxy → need full browser session (see sources.md).

## Dedup
- Dedup by **jobId** using regex `\d{8,}` (LinkedIn ids are 10 digits). `\d{6,7}` truncates the id → duplicates leak back.
- `seen.json` merge key = `slug(company)+slug(title)`. Reposts with tweaked titles may slip through — accept over-inclusion over misses.

## Scoring — two tiers, be honest
- For large volume you can't fetch every JD → **card-level** score (title+company+industry+location).
- **Mandatory**: prefix `[Card-level]` in `rationale` + red-flag "JD not read". State the JD-verified vs card-level ratio on delivery. Never dress card-level up as JD-verified.
- Don't keyword-match: judge semantically. Don't inflate scores — off-industry jobs should score <60 and sink; a fit≥65 filter hides them.
- Pitch must trace to real `cv_evidence` — no invented achievements (lying in a pitch backfires at interview).

## Dashboard
- `build_dashboard.py` is stdlib-only. Empty `scored_jobs.json` (`[]`) still renders an empty page — check the crawl produced jobs before blaming the script.
- Strip `jd_text` from `scored_jobs.json` before rendering (keeps files small; dashboard doesn't use it).

## Re-runs
- Don't `--force` extract_profile each run — it overwrites hand-tuned criteria.
- Name dashboards `YYYY-MM-DD-jobs.html` to keep history instead of overwriting.
