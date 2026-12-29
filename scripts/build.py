#!/usr/bin/env python3
"""Build the GitHub Pages site into _site/.

Reads reports.json, checks that every report folder is listed (and the
reverse), renders a bilingual index page, and copies reports and covers.
Standard library only. Usage: python3 scripts/build.py [--out _site]
"""
import argparse
import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
COVERS = ROOT / "covers"


def esc(s):
    return html.escape(str(s), quote=True)


def bi(pair, tag="span"):
    """Render a {zh, en} pair as two language-tagged elements."""
    return f'<{tag} lang="zh">{esc(pair["zh"])}</{tag}><{tag} lang="en">{esc(pair["en"])}</{tag}>'


def validate(manifest):
    errors = []
    listed = [r["slug"] for r in manifest["reports"]]
    if len(listed) != len(set(listed)):
        errors.append("duplicate slug in reports.json")
    on_disk = {p.name for p in REPORTS.iterdir() if p.is_dir()}
    for slug in listed:
        if not (REPORTS / slug / "index.html").is_file():
            errors.append(f"reports/{slug}/index.html is missing")
    for slug in sorted(on_disk - set(listed)):
        errors.append(f"reports/{slug}/ is not listed in reports.json")
    for r in manifest["reports"]:
        for key in ("title", "summary", "kind"):
            if not all(r.get(key, {}).get(l) for l in ("zh", "en")):
                errors.append(f"{r['slug']}: {key} needs both zh and en")
    return errors


def card(r):
    slug = r["slug"]
    covers = ""
    for lang in ("zh", "en"):
        if (COVERS / f"{slug}.{lang}.png").is_file():
            covers += (f'<img lang="{lang}" src="covers/{esc(slug)}.{lang}.png" '
                       f'alt="" loading="lazy" width="1280" height="800">')
    if not covers:
        covers = f'<div class="placeholder">{bi(r["kind"])}</div>'
    tags = "".join(f"<li>{bi(t)}</li>" for t in r.get("tags", []))
    tag_keys = " ".join(t["en"].lower().replace(" ", "-") for t in r.get("tags", []))
    return f"""
<article class="card" data-tags="{esc(tag_keys)}">
  <a href="reports/{esc(slug)}/" class="cover">{covers}</a>
  <div class="body">
    <p class="meta"><span class="kind">{bi(r["kind"])}</span><time datetime="{esc(r["date"])}">{esc(r["date"])}</time></p>
    <h2><a href="reports/{esc(slug)}/">{bi(r["title"])}</a></h2>
    <p class="summary">{bi(r["summary"])}</p>
    <ul class="tags">{tags}</ul>
  </div>
</article>"""


def filters(reports):
    seen = {}
    for r in reports:
        for t in r.get("tags", []):
            seen.setdefault(t["en"].lower().replace(" ", "-"), t)
    buttons = '<button aria-pressed="true" data-tag=""><span lang="zh">全部</span><span lang="en">All</span></button>'
    for key, t in sorted(seen.items()):
        buttons += f'<button aria-pressed="false" data-tag="{esc(key)}">{bi(t)}</button>'
    return buttons


def render(manifest):
    site = manifest["site"]
    reports = sorted(manifest["reports"], key=lambda r: r["date"], reverse=True)
    template = (ROOT / "site" / "index.template.html").read_text(encoding="utf-8")
    return (template
            .replace("{{TITLE_EN}}", esc(site["title"]["en"]))
            .replace("{{TITLE}}", bi(site["title"]))
            .replace("{{TAGLINE}}", bi(site["tagline"]))
            .replace("{{COUNT}}", str(len(reports)))
            .replace("{{FILTERS}}", filters(reports))
            .replace("{{CARDS}}", "".join(card(r) for r in reports)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "_site"))
    args = ap.parse_args()

    manifest = json.loads((ROOT / "reports.json").read_text(encoding="utf-8"))
    errors = validate(manifest)
    if errors:
        print("\n".join("error: " + e for e in errors), file=sys.stderr)
        sys.exit(1)

    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(REPORTS, out / "reports")
    if COVERS.is_dir():
        shutil.copytree(COVERS, out / "covers")
    (out / "index.html").write_text(render(manifest), encoding="utf-8")
    (out / ".nojekyll").write_text("")
    print(f"built {len(manifest['reports'])} reports into {out}")


if __name__ == "__main__":
    main()
