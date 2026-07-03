"""Injects dashboard_data.json into the HTML template to produce a single
self-contained dashboard.html (works offline from file://, only Chart.js
comes from CDN)."""

from pathlib import Path

BASE = Path(__file__).resolve().parent
data = (BASE / "dashboard_data.json").read_text(encoding="utf-8")
template = (BASE / "dashboard_template.html").read_text(encoding="utf-8")
html = template.replace("/*__DATA__*/null", data)
(BASE / "dashboard.html").write_text(html, encoding="utf-8")
print(f"Wrote dashboard.html ({len(html)//1024} KB)")
