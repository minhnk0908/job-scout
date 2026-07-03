---
name: job-scout
description: |
  Scan job boards for roles matching a CV, then rank them + write a per-job "why you" pitch
  (surface + score + pitch — does NOT auto-generate CVs or auto-apply). Pipeline: parse CV → profile →
  crawl multi-source (LinkedIn guest API + VietnamWorks) → normalize + dedup → 6-dimension MECE fit score
  → HTML + CSV dashboard. Re-runnable weekly with dedup of already-seen jobs.

  TRIGGERS:
  - "find jobs", "scan jobs", "jobs matching my CV", "job search", "job-scout"
  - "scan LinkedIn jobs", "search VietnamWorks / job boards", "new jobs this week"
  - "tìm việc", "quét job", "job phù hợp CV"
---

# job-scout — Scan & score jobs against a CV

A reusable, personal job-search assistant. Give it a CV and target criteria; it crawls job boards,
scores each opening against the profile on 6 MECE dimensions, and writes a tailored 3-bullet pitch per job.
It **surfaces + scores + pitches** — you apply yourself.

## Configuration (set once per user)

Edit these or pass as flags — nothing personal is hard-coded:
- **CV file**: any `.html` / `.txt` / `.md` CV. Pass `--cv <path>`.
- **Output dir**: default `./job-hunt/` (change with `--out-dir`). Holds `profile.json`, `scored_jobs.json`,
  `seen.json`, and dated dashboards.
- **Target location**: default `Ho Chi Minh City, Vietnam` — change in the crawl URL / profile for other cities.

## Pre-flight
1. Read [gotchas.md](gotchas.md) — real failure modes.
2. Read the CV to gather evidence for pitches.
3. Confirm/adjust target criteria in `profile.json` (Step 1) before crawling.
4. Run [verification/checklist.md](verification/checklist.md) before delivering.

## Engine
| Need | Tool |
|---|---|
| Crawl LinkedIn guest API + VietnamWorks (no login) | **skill `browser-act`** (`stealth-extract`) |
| Broad discovery (career pages, headhunters) | `exa` MCP + WebSearch (optional) |
| Render dashboard HTML + CSV | `scripts/build_dashboard.py` (stdlib only) |

## Pipeline

### Step 1 — Profile (once, cached)
```bash
python3 "Skill/job-scout/scripts/extract_profile.py" --cv <path-to-cv> --out-dir <dir>
```
→ `profile.json`: target_titles, seniority, must_have_skills, industries, locations, comp band, dealbreakers +
`cv_evidence` (achievement lines for pitches). **Editable** — tune the criteria, re-run won't overwrite unless `--force`.

### Step 2 — Crawl (VERIFIED channels — no login)
Details + endpoints: [references/sources.md](references/sources.md). Guard each call against hangs (macOS has no
`timeout`): `perl -e 'alarm 60; exec @ARGV' browser-act stealth-extract "<url>" --content-type markdown`.

1. **LinkedIn guest API** (primary, no login):
   - List: `.../jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=<kw>&location=<loc>&start=0` (paginate `start=10,20…`).
   - Full JD: `.../jobs-guest/jobs/api/jobPosting/<jobId>`. Do NOT extract `jobs/view/…` (login-wall).
2. **VietnamWorks** (secondary, shows salary): `https://www.vietnamworks.com/viec-lam?q=<kw>`.
3. **exa + WebSearch** (optional): company career pages + headhunters.
> Some boards (e.g. TopCV) hard-block `stealth-extract` (Cloudflare) → need a full browser session. Skip unless asked.

### Step 3 — Normalize + dedup
- Parse each card → job record (see sources.md schema).
- **Dedup by jobId** (LinkedIn id = 10 digits → use regex `\d{8,}`, not `\d{6,7}`) against `seen.json`; add new ones.
- Dedup on merge by `slug(company)+slug(title)`.

### Step 4 — Fit score (6 MECE dimensions)
Rubric: [references/scoring.md](references/scoring.md) → `fit_score` 0-100 + `rationale` + `red_flags` +
`pitch` (3 "why you" bullets mapping cv_evidence to what the JD needs). **Use reasoning, not keyword matching.**
- **JD-verified**: fetched full JD → accurate score + tailored pitch (use for top / soon-to-apply jobs).
- **Card-level**: scored from title+company+industry+location for volume → **prefix `[Card-level]`** in rationale
  + red-flag "JD not read". Never let card-level masquerade as JD-verified; state the ratio when delivering.

### Step 5 — Dashboard
```bash
python3 "Skill/job-scout/scripts/build_dashboard.py" --in <dir>/scored_jobs.json --out <dir>/YYYY-MM-DD-jobs.html
```
→ ranked HTML (score bar, pitch, red flags, Apply button, source/fit filters) + CSV.

## Crawl-to-N (large volume, e.g. 100 jobs)
1. Loop keyword clusters × pagination (`start=0,10,20`) → collect raw.
2. Parse → dedup by 10-digit jobId vs `seen.json`.
3. Filter title noise (drop engineer/merchandiser/R&D/tax/legal/QA/marketing-only/hotel/pharma…) + rank (sector, seniority, location).
4. Fetch JD for top ~15-25 (JD-verified); card-level score the rest to hit target; merge.
5. State the JD-verified vs card-level ratio on delivery.

## Re-run weekly
Repeat Steps 2→5. `seen.json` ensures only new jobs surface. Can wrap `/loop` or `schedule`.

## Boundaries
- ❌ Does NOT auto-generate CVs/cover letters per job (surface + pitch only).
- ❌ Does NOT auto-apply / submit forms.
- 🔒 Job-hunting is sensitive: use the applicant's PERSONAL LinkedIn/email only; keep output local; don't leak
  targeted companies to shared logs.

---
**Version**: 1.0 (shareable/generic) · Adapted from an internal job-hunter skill.
