from __future__ import annotations

import argparse
from pathlib import Path

import markdown

CSS = """
body {
  margin: 2rem auto;
  max-width: 980px;
  padding: 0 1rem;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  line-height: 1.65;
  color: #1f2937;
}
nav {
  margin-bottom: 1.4rem;
  padding: 0.8rem 1rem;
  background: #f1f5f9;
  border-radius: 10px;
}
nav a {
  margin-right: 1rem;
  font-weight: 600;
  color: #1d4ed8;
  text-decoration: none;
}
pre {
  background: #0f172a;
  color: #e2e8f0;
  padding: 0.9rem;
  border-radius: 8px;
  overflow-x: auto;
}
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}
"""


def build_page(title: str, nav_html: str, body_html: str) -> str:
    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>{title}</title>
  <style>{CSS}</style>
</head>
<body>
{nav_html}
{body_html}
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="docs")
    parser.add_argument("--output", default="site")
    args = parser.parse_args()

    src = Path(args.source)
    dst = Path(args.output)
    dst.mkdir(parents=True, exist_ok=True)

    md_files = sorted(src.glob("*.md"))
    nav = "<nav>" + "".join(
        [f'<a href="{f.stem}.html">{f.stem}</a>' for f in md_files]
    ) + "</nav>"

    for f in md_files:
        html = markdown.markdown(
            f.read_text(encoding="utf-8"),
            extensions=["fenced_code", "tables", "toc"],
        )
        page = build_page(f.stem, nav, html)
        (dst / f"{f.stem}.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
