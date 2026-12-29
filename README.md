# Tech Reports · 技术报告

Illustrated, bilingual (中文 / English) technical reports. Each report is one self-contained HTML file and works on its own; GitHub Pages adds an index page on top.

Site: https://hustshawn.github.io/tech-reports/

## Layout

```
reports/<slug>/index.html   one report, unchanged from the original file
covers/<slug>.{zh,en}.png   cover screenshots shown on the index (optional)
reports.json                index metadata: title, summary, kind, tags, date (zh + en)
site/index.template.html    index page template
scripts/build.py            validates reports.json and builds _site/
scripts/covers.mjs          regenerates cover screenshots with Playwright
```

## Add a report

1. Copy the HTML to `reports/<slug>/index.html` (lowercase, hyphenated slug).
2. Add an entry to `reports.json` with `zh` and `en` text for `title`, `summary` and `kind`.
3. Generate covers: `node scripts/covers.mjs <slug>`.
4. Check locally: `python3 scripts/build.py && python3 -m http.server 8000 --bind 127.0.0.1 --directory _site`.
5. Push to `main`. The `Deploy Pages` workflow builds and publishes the site.

`build.py` fails if a folder under `reports/` is missing from `reports.json`, or the other way round.
