"""Fetch Google Scholar stats for the homepage citation counter.

Writes results/gs_data.json (read by _includes/fetch_google_scholar_stats.html)
and results/gs_data_shieldsio.json. Exits non-zero when Scholar returns no
citation count, so a blocked/captcha'd run never overwrites good data.
"""
import json
import os
import sys
from datetime import datetime, timezone

from scholarly import scholarly

author = scholarly.search_author_id(os.environ["GOOGLE_SCHOLAR_ID"])
scholarly.fill(author, sections=["basics", "indices", "counts"])

citedby = author.get("citedby")
if not isinstance(citedby, int) or citedby <= 0:
    sys.exit(f"No citation count returned (got {citedby!r}); refusing to publish.")

data = {
    "name": author.get("name"),
    "citedby": citedby,
    "hindex": author.get("hindex"),
    "i10index": author.get("i10index"),
    "cites_per_year": author.get("cites_per_year", {}),
    "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
}

os.makedirs("results", exist_ok=True)
with open("results/gs_data.json", "w") as f:
    json.dump(data, f, ensure_ascii=False)
with open("results/gs_data_shieldsio.json", "w") as f:
    json.dump({"schemaVersion": 1, "label": "citations", "message": str(citedby)}, f)

print(json.dumps(data, indent=2, ensure_ascii=False))
