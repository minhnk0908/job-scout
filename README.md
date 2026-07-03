# job-scout

A personal job-search assistant for Claude Code. Point it at your CV; it crawls job boards, scores every
opening against your profile on 6 dimensions, and writes a tailored "why you" pitch per job. It **surfaces +
scores + pitches** — you review and apply yourself. No auto-generated CVs, no auto-apply.

![job-scout dashboard](assets/dashboard-demo.png)

> The dashboard above uses sample data. Each card shows the fit score, a "why you" pitch mapped to your CV,
> red flags, and an Apply link. Jobs marked `[Card-level]` were scored from the listing only — read the full JD first.

## What you get
- A ranked **HTML dashboard** (score bar, per-job pitch, red flags, Apply button, source/fit filters) + a **CSV**.
- Re-runnable weekly — already-seen jobs are deduped so only new ones surface.

## Prerequisites
- **Claude Code** with skills enabled.
- **browser-act CLI** (the crawl engine): `uv tool install browser-act-cli --python 3.12`, then `browser-act auth login`.
  Used only for read-only page extraction. Crawling LinkedIn's guest API and VietnamWorks needs **no login**.
- **Python 3** (scripts are stdlib-only — no pip installs).
- Optional: `exa` MCP for broader company/career-page discovery.

## Install
Drop the `job-scout/` folder into your skills directory (or import `job-scout.skill`). Claude picks it up via the
trigger phrases in `SKILL.md` (e.g. "find jobs matching my CV", "scan LinkedIn jobs", "tìm việc").

## Usage

### 1. Build your profile (once)
```bash
python3 job-scout/scripts/extract_profile.py --cv path/to/your-cv.html --out-dir ./job-hunt
```
Then **open `./job-hunt/profile.json` and edit** the criteria to match you:
`target_titles`, `seniority`, `must_have_skills`, `industries`, `locations`, `comp_band`, `dealbreakers`.
(`cv_evidence` is auto-extracted from your CV — leave it; it feeds the pitches.)
Re-running won't overwrite your edits unless you pass `--force`.

### 2. Ask Claude to scan
Just say something like *"scan jobs matching my CV"*. Claude will (per `SKILL.md`):
- crawl LinkedIn guest API + VietnamWorks for your target titles × industries,
- dedup against `./job-hunt/seen.json`,
- score each job (JD-verified for top matches, card-level for volume),
- build the dashboard.

### 3. Open the dashboard
```
./job-hunt/YYYY-MM-DD-jobs.html   (+ .csv)
```
Filter by source or minimum fit. Jobs marked **`[Card-level]`** in their rationale were scored from the listing
only (JD not read) — read the full JD before applying to those.

## Configuration at a glance
| Setting | How |
|---|---|
| CV file | `--cv <path>` (.html / .txt / .md) |
| Output folder | `--out-dir <dir>` (default `./job-hunt`) |
| Target location | edit the crawl URL / `profile.json` (example uses Ho Chi Minh City) |
| Target roles / industries | edit `profile.json` |

## How scoring works
6 MECE dimensions — Title/Role (25), Seniority (15), Skill overlap (20), Industry (15), Location (15),
Comp/Company (10) → `fit_score` 0-100. Bands: ≥80 strong · 65-79 worth a look · <65 stretch. Dealbreakers cap a
job at ≤40. Full rubric: `references/scoring.md`.

## Boundaries & privacy
- Does **not** auto-generate CVs/cover letters or auto-apply — it surfaces and pitches only.
- Job-hunting is sensitive: use your **personal** LinkedIn/email, keep output local, don't push targeted company
  names to shared logs.
- Some boards (e.g. TopCV) hard-block anonymous extraction and need a full browser session — see `references/sources.md`.

## Files
```
job-scout/
├── SKILL.md                     # the skill Claude reads
├── README.md                    # this file
├── gotchas.md                   # known failure modes (read before running)
├── references/sources.md        # crawl endpoints + job schema
├── references/scoring.md        # 6-dimension fit rubric + pitch rules
├── verification/checklist.md    # pre-delivery quality checklist
└── scripts/
    ├── extract_profile.py       # CV -> profile.json
    └── build_dashboard.py       # scored_jobs.json -> HTML + CSV
```

## Troubleshooting
- **Empty crawl results**: macOS has no `timeout` — guard calls with `perl -e 'alarm 60; exec @ARGV' browser-act …`
  (already documented in `gotchas.md`).
- **Duplicates leaking back**: dedup by the 10-digit LinkedIn jobId (`\d{8,}`), not `\d{6,7}`.
- **Login-wall / hang**: extract the guest API endpoints, not `…/jobs/view/…` pages.

---
Version 1.0 (shareable). Adapt the location and target criteria to each user.
