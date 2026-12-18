"""Turn a Naukri Apify export (JSON) into seed jobs for the weekly pulse, without storing descriptions.

  python scripts/seed_jobs.py data/seed/naukri-2026-12-13.json export1.json export2.json

Each seed job keeps only: title, company, location, country, source, date, years, link and the skills found.
Seed jobs older than 45 days drop out of the pulse by themselves.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from jobs_pulse import to_row

out, files = sys.argv[1], sys.argv[2:]
rows = []
for f in files:
    for it in json.load(open(f, encoding="utf-8")):
        r = to_row("Naukri", "India", it)
        if r["url"]:
            rows.append(r)
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
json.dump(rows, open(out, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(len(rows), "seed jobs ->", out)
