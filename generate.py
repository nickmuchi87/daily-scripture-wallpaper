"""Render today's wallpaper into site/ (run daily by GitHub Actions; published with GitHub Pages)."""
import datetime as dt, hashlib, json, os, shutil
from zoneinfo import ZoneInfo

import app  # reuses passage order, image generation and rendering
import render

tz = os.environ.get("WALLPAPER_TZ", "Australia/Melbourne")
day = dt.datetime.now(ZoneInfo(tz)).date()
idx, p = app.passage_for(day)
seed = int(hashlib.sha256(day.isoformat().encode()).hexdigest(), 16) % 2**31
art = app.generate_art(p, seed)
img = render.render(p, art, seed=seed)

out = "site"
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out)
img.save(f"{out}/today.jpg", "JPEG", quality=92, subsampling=0)
json.dump({"date": day.isoformat(), "reference": p["ref"], "text": p["text"],
           "illustration": "ai" if art is not None else "fallback",
           "translation": "Berean Standard Bible (public domain)"},
          open(f"{out}/today.json", "w"), ensure_ascii=False, indent=1)
open(f"{out}/index.html", "w").write(
    f"<meta name=viewport content='width=device-width'><title>{p['ref']}</title>"
    f"<img src='today.jpg' style='width:100%;max-width:430px'>")
print(day, p["ref"], "illustration:", "ai" if art is not None else "fallback")
