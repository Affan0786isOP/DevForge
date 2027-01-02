"""Writes public/sitemap.xml."""
import json
from datetime import date
from pathlib import Path

root = Path(__file__).resolve().parents[1]
pages = json.loads((root / "pages.json").read_text(encoding="utf-8"))
urls = "".join(f"<url><loc>https://www.example.com{p['path']}</loc><lastmod>{p['updated']}</lastmod></url>"
               for p in pages if not (p["path"].startswith("/drafts/") or p["path"] == "/cart"))
(root / "public" / "sitemap.xml").write_text(
    f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
