#!/usr/bin/env python3
"""
extract_profile.py — Parse a CV (HTML/TXT/MD) -> profile.json for job-scout.

Produces editable search criteria + cv_evidence (achievement lines used to craft pitches).
Nothing personal is hard-coded: the CV is the only input. Does NOT overwrite an existing
profile.json unless --force (so hand-tuned criteria survive re-runs).

Usage:
    python3 extract_profile.py --cv path/to/cv.html
    python3 extract_profile.py --cv cv.md --out-dir ./job-hunt
    python3 extract_profile.py --cv cv.html --force
"""
import argparse
import json
import os
import re
import sys


def strip_markup(text: str) -> str:
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = (text.replace("&amp;", "&").replace("&nbsp;", " ")
                .replace("&times;", "x").replace("&#8599;", ""))
    return re.sub(r"\s+", " ", text).strip()


def extract_evidence(text: str) -> list:
    """Pull achievement-bearing sentences (quantified or strong action verbs)."""
    sentences = re.split(r"(?<=[.!?])\s+|(?<=%)\s+", text)
    strong = re.compile(
        r"(\d|%|P&L|led|built|launched|owns?|scaled?|cut|grew|drove|managed|"
        r"partnership|revenue|growth|team|#1|award)", re.I)
    ev, seen = [], set()
    for s in sentences:
        s = s.strip(" ·—-")
        if 25 <= len(s) <= 220 and strong.search(s):
            key = s.lower()[:60]
            if key not in seen:
                seen.add(key)
                ev.append(s)
    return ev[:20]


def guess_emails(raw: str) -> list:
    return list(dict.fromkeys(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", raw)))[:2]


def build_profile(text: str, emails: list) -> dict:
    """Starter criteria — EDIT these to match the applicant. Evidence is auto-extracted."""
    return {
        "_note": "EDIT this file to match the applicant. Re-running won't overwrite unless --force.",
        "candidate": {
            "name": "",                       # fill in
            "email": emails[0] if emails else "",
            "linkedin": "",                   # fill in
            "location": "",                   # e.g. Ho Chi Minh City, Vietnam
        },
        # === Search criteria — EDIT ===
        "target_titles": [
            "Head of ...", "Director", "Manager", "Lead"
        ],
        "seniority": ["Manager", "Senior Manager", "Head", "Director"],
        "must_have_skills": [],               # e.g. ["partnership", "P&L ownership"]
        "nice_to_have_skills": [],
        "industries": [],                     # e.g. ["fintech", "logistics", "e-commerce"]
        "locations": [],                      # e.g. ["Ho Chi Minh City", "Remote"]
        "comp_band": {"min": None, "target": None, "note": "optional salary filter"},
        "dealbreakers": [
            "individual-contributor role with no management (if seeking leadership)",
            "role fully outside target location with no remote option",
            "industry far outside target",
        ],
        # === Pitch raw material (auto-extracted from CV) ===
        "cv_evidence": extract_evidence(text),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cv", required=True, help="path to CV (.html/.txt/.md)")
    ap.add_argument("--out-dir", default="./job-hunt")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(args.cv):
        print(f"CV not found: {args.cv}", file=sys.stderr)
        return 1
    out = os.path.join(args.out_dir, "profile.json")
    if os.path.exists(out) and not args.force:
        print(f"profile.json already exists: {out}\n  (use --force to regenerate from CV)")
        return 0

    with open(args.cv, encoding="utf-8") as f:
        raw = f.read()
    text = strip_markup(raw)
    profile = build_profile(text, guess_emails(raw))

    os.makedirs(args.out_dir, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)

    print(f"Wrote profile: {out}")
    print(f"  - {len(profile['cv_evidence'])} evidence lines for pitches")
    print("  - EDIT target_titles / industries / locations / skills before crawling.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
