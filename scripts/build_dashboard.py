#!/usr/bin/env python3
"""
build_dashboard.py — Render scored_jobs.json -> dashboard HTML + CSV.

Dashboard: xếp hạng theo fit_score, thanh score màu, pitch "why you", red flags, nút Apply.
Self-contained (stdlib), zero-CDN, filter theo nguồn + fit tối thiểu.

Job schema (mỗi phần tử của scored_jobs.json):
{
  "title": str, "company": str, "location": str, "url": str,
  "source": str, "posted_date": str|null, "salary": str|null,
  "fit_score": int(0-100), "rationale": str,
  "red_flags": [str], "pitch": [str, str, str]
}

Usage:
    python3 build_dashboard.py --in <scored_jobs.json> --out <YYYY-MM-DD-jobs.html>
"""
import argparse
import csv
import html
import json
import os
import sys


def score_color(s: int) -> str:
    if s >= 80:
        return "#1a7f37"   # xanh — strong fit
    if s >= 65:
        return "#bf8700"   # vàng — worth a look
    return "#8a8a8a"       # xám — weak


def score_band(s: int) -> str:
    if s >= 80:
        return "Strong fit"
    if s >= 65:
        return "Worth a look"
    return "Stretch / weak"


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""))


def render_card(j: dict) -> str:
    s = int(j.get("fit_score", 0))
    color = score_color(s)
    pitch = j.get("pitch") or []
    pitch_html = "".join(f"<li>{esc(p)}</li>" for p in pitch)
    flags = j.get("red_flags") or []
    flags_html = ""
    if flags:
        flags_html = ('<div class="flags"><span class="flag-label">⚠ Red flags</span><ul>'
                      + "".join(f"<li>{esc(fl)}</li>" for fl in flags) + "</ul></div>")
    meta_bits = [esc(j.get("company")), esc(j.get("location"))]
    if j.get("salary"):
        meta_bits.append(esc(j["salary"]))
    if j.get("posted_date"):
        meta_bits.append(esc(j["posted_date"]))
    meta = " · ".join(b for b in meta_bits if b)
    src = esc(j.get("source"))
    url = esc(j.get("url"))
    apply_btn = f'<a class="apply" href="{url}" target="_blank" rel="noopener">Apply ↗</a>' if url else ""
    return f"""
    <article class="card" data-score="{s}" data-source="{src}">
      <div class="score" style="--c:{color}">
        <span class="num">{s}</span><span class="band">{score_band(s)}</span>
      </div>
      <div class="body">
        <div class="top">
          <h3>{esc(j.get('title'))}</h3>
          <span class="src">{src}</span>
        </div>
        <div class="meta">{meta}</div>
        <p class="rationale">{esc(j.get('rationale'))}</p>
        <div class="pitch"><span class="pitch-label">Why you</span><ul>{pitch_html}</ul></div>
        {flags_html}
        {apply_btn}
      </div>
    </article>"""


def render_html(jobs: list, title: str) -> str:
    jobs = sorted(jobs, key=lambda j: int(j.get("fit_score", 0)), reverse=True)
    sources = sorted({str(j.get("source", "")) for j in jobs if j.get("source")})
    src_opts = "".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in sources)
    cards = "".join(render_card(j) for j in jobs)
    strong = sum(1 for j in jobs if int(j.get("fit_score", 0)) >= 80)
    mid = sum(1 for j in jobs if 65 <= int(j.get("fit_score", 0)) < 80)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
 :root{{--bg:#0f1115;--card:#181b22;--line:#272b34;--txt:#e6e8ec;--dim:#9aa0aa;--accent:#2563eb}}
 *{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--txt);
   font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;line-height:1.5}}
 header{{padding:28px 24px 12px;max-width:1000px;margin:0 auto}}
 h1{{font-size:22px;margin:0 0 4px}} .sub{{color:var(--dim);font-size:14px}}
 .stats{{display:flex;gap:18px;margin:14px 0 0;font-size:13px;color:var(--dim);flex-wrap:wrap}}
 .stats b{{color:var(--txt)}}
 .controls{{max-width:1000px;margin:16px auto 0;padding:0 24px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}}
 select,input{{background:var(--card);color:var(--txt);border:1px solid var(--line);border-radius:8px;padding:7px 10px;font-size:13px}}
 main{{max-width:1000px;margin:8px auto 60px;padding:0 24px;display:flex;flex-direction:column;gap:12px}}
 .card{{display:flex;gap:16px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;transition:border-color .15s}}
 .card:hover{{border-color:var(--accent)}}
 .score{{flex:0 0 78px;display:flex;flex-direction:column;align-items:center;justify-content:center;
   border-right:1px solid var(--line);padding-right:14px}}
 .score .num{{font-size:30px;font-weight:700;color:var(--c);line-height:1}}
 .score .band{{font-size:10px;color:var(--dim);text-align:center;margin-top:5px;text-transform:uppercase;letter-spacing:.04em}}
 .body{{flex:1;min-width:0}}
 .top{{display:flex;justify-content:space-between;gap:10px;align-items:baseline}}
 .top h3{{margin:0;font-size:16px}}
 .src{{font-size:11px;color:var(--dim);background:#20242d;padding:2px 8px;border-radius:20px;white-space:nowrap}}
 .meta{{color:var(--dim);font-size:13px;margin:3px 0 8px}}
 .rationale{{margin:0 0 10px;font-size:14px}}
 .pitch-label,.flag-label{{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--accent);font-weight:600}}
 .pitch ul,.flags ul{{margin:5px 0 0;padding-left:18px;font-size:13px}}
 .pitch li{{margin:2px 0}} .flags{{margin-top:10px}} .flag-label{{color:#e0803a}}
 .flags li{{margin:2px 0;color:#d9b38c}}
 .apply{{display:inline-block;margin-top:12px;background:var(--accent);color:#111;font-weight:600;
   text-decoration:none;padding:7px 16px;border-radius:8px;font-size:13px}}
 .apply:hover{{opacity:.9}}
 .hidden{{display:none}}
</style></head><body>
<header>
  <h1>{esc(title)}</h1>
  <div class="sub">Ranked by CV fit · surface + score + pitch</div>
  <div class="stats">
    <span><b>{len(jobs)}</b> jobs</span>
    <span><b style="color:#1a7f37">{strong}</b> strong fit (≥80)</span>
    <span><b style="color:#bf8700">{mid}</b> worth a look (65–79)</span>
  </div>
</header>
<div class="controls">
  <label>Source <select id="fSrc"><option value="">All</option>{src_opts}</select></label>
  <label>Fit ≥ <input id="fMin" type="number" min="0" max="100" value="0" style="width:70px"></label>
  <span id="count" class="sub"></span>
</div>
<main id="list">{cards}</main>
<script>
 const list=document.getElementById('list'),fSrc=document.getElementById('fSrc'),
       fMin=document.getElementById('fMin'),count=document.getElementById('count');
 function apply(){{
   const src=fSrc.value, min=parseInt(fMin.value||0,10); let n=0;
   list.querySelectorAll('.card').forEach(c=>{{
     const ok=(!src||c.dataset.source===src)&&(parseInt(c.dataset.score,10)>=min);
     c.classList.toggle('hidden',!ok); if(ok)n++;
   }});
   count.textContent=n+' shown';
 }}
 fSrc.onchange=apply; fMin.oninput=apply; apply();
</script>
</body></html>"""


def write_csv(jobs: list, path: str):
    cols = ["fit_score", "title", "company", "location", "source",
            "salary", "posted_date", "url", "rationale", "red_flags", "pitch"]
    jobs = sorted(jobs, key=lambda j: int(j.get("fit_score", 0)), reverse=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for j in jobs:
            w.writerow([
                j.get("fit_score", ""), j.get("title", ""), j.get("company", ""),
                j.get("location", ""), j.get("source", ""), j.get("salary", ""),
                j.get("posted_date", ""), j.get("url", ""), j.get("rationale", ""),
                " | ".join(j.get("red_flags") or []),
                " | ".join(j.get("pitch") or []),
            ])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    ap.add_argument("--title", default="Job Hunt Dashboard")
    args = ap.parse_args()

    if not os.path.exists(args.inp):
        print(f"✗ Không tìm thấy input: {args.inp}", file=sys.stderr)
        return 1
    with open(args.inp, encoding="utf-8") as f:
        jobs = json.load(f)
    if not isinstance(jobs, list):
        print("✗ Input phải là JSON array các job.", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render_html(jobs, args.title))
    csv_path = os.path.splitext(args.out)[0] + ".csv"
    write_csv(jobs, csv_path)

    print(f"✓ Dashboard: {args.out}")
    print(f"✓ CSV:       {csv_path}")
    print(f"  {len(jobs)} job rendered.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
