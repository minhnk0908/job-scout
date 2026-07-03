# Sources & job schema

## Job schema (normalize every source to this)

```json
{
  "title":       "Head of Commercial",
  "company":     "Company name",
  "location":    "Ho Chi Minh City",
  "url":         "https://... (apply/JD link)",
  "source":      "LinkedIn | VietnamWorks | career-page | exa",
  "posted_date": "2026-06-28 or '3 days ago'",
  "salary":      "Negotiable / 50-70M / null",
  "jd_text":     "full JD text (input for scoring — not shown on dashboard)"
}
```

After scoring, drop `jd_text` and add `fit_score`, `rationale`, `red_flags`, `pitch`.

## How to crawl (via skill `browser-act stealth-extract`) — VERIFIED

> No browser session / no login needed for the channels below. Guard each call against hangs (macOS has no
> `timeout`): `perl -e 'alarm 60; exec @ARGV' browser-act stealth-extract "<url>" --content-type markdown`

### 1. LinkedIn guest API — primary channel (no login, no anti-bot wall)
- **List** (10 jobs/page):
  `https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=<kw>&location=<City%2C%20Country>&start=0`
  - Paginate: `start=10,20,30…`. Recent only: add `&f_TPR=r2592000` (30 days), `r604800` (7 days).
  - Markdown returns `- [title](…/jobs/view/<slug>-<jobId>?…)` + `#### [company]` + freshness. jobId = trailing 10 digits.
- **Full JD for one job**: `https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/<jobId>` → full description + Seniority/Industry.
  - Do NOT extract `https://…/jobs/view/…` directly → login-wall, hangs.
- Keyword is a plain search string (no boolean needed). Combine title + sector (e.g. "Business Development Manager fintech") to cut noise; bare titles ("Sales Director") pull lots of manufacturing.

### 2. VietnamWorks — secondary, SHOWS SALARY (VN market)
- List: `https://www.vietnamworks.com/viec-lam?q=<kw>` → cards:
  `## [title](…-<id>-jv?…)` + `[company](…)` + meta line `salary + location + freshness`.
  - Parse regex: `## \[(title)\]\((url-…-\d{6,7}-jv)\)\s*\n\[(company)\]…\n(meta)`
- Full JD: extract the `…-<id>-jv` URL directly (grep out site chrome).

### 3. exa + WebSearch — broad discovery (optional)
- WebSearch mostly returns board landing pages (not individual cards) → use to find company career pages / headhunters.
- `web_search_exa` / `company_research_exa` (if exa MCP configured): target-company career pages + recruiters.

### Blocked boards
- Some boards (e.g. TopCV) hard-block `stealth-extract` (Cloudflare) even with `--dynamic-proxy`. To crawl them you
  need a full browser session: `browser open` → `wait stable` → `scroll` (lazy-load) → `get markdown`, possibly
  `--headed` so the user clears the challenge once. Skip unless the user asks — it's heavy.

## Notes
- Many sites deliver JD via XHR JSON → `network requests --filter <api>` can be cleaner than DOM parse (full-session mode).
- Localize `location` and keyword clusters per user (this doc uses Ho Chi Minh City as the example).
