"""Render local HTML previews without changing the GitHub Markdown sources."""
from html import escape, unescape
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit, urlunsplit

import mistune


ROOT = Path(__file__).resolve().parents[1]
PAGES = urlsplit("https://trashchenkov.github.io/llm-api-webinar/")
MIRRORS = {
    ROOT / name for name in (
        "README.md", "GLOSSARY.md",
        "slides/README.md", "demos/codex/README.md",
        "extras/README.md",
    )
}
HREF = re.compile(r'(?<![\w-])href="([^"]+)"')
STYLE = """
:root{color-scheme:light dark;font:17px/1.58 system-ui,sans-serif}
body{margin:0}main{max-width:900px;margin:auto;padding:28px 22px 80px}
nav{display:flex;flex-wrap:wrap;gap:10px 24px;margin:0 0 32px}
h1{line-height:1.16}h2,h3{margin-top:1.7em}a{text-underline-offset:3px}
pre{overflow:auto;padding:12px 16px;background:#edf2f7;border-radius:6px}
code{font-size:.9em}table{border-collapse:collapse;display:block;overflow:auto}
th,td{border:1px solid #8796a0;padding:6px 10px}
@media(prefers-color-scheme:dark){pre{background:#242c36}}
"""


class Renderer(mistune.HTMLRenderer):
    def __init__(self):
        super().__init__(escape=False)
        self.ids = set()

    def heading(self, text, level, **attrs):
        plain = unescape(re.sub(r"<[^>]*>", "", text))
        stem = re.sub(r"[^\w-]", "", re.sub(r"\s+", "-", plain.strip().lower()))
        slug, n = stem, 1
        while slug in self.ids:
            slug, n = f"{stem}-{n}", n + 1
        self.ids.add(slug)
        return super().heading(text, level, **{**attrs, "id": slug})


def rewrite_links(text, source):
    def replace(match):
        link = urlsplit(unescape(match[1]))
        if (link.scheme, link.netloc) == (PAGES.scheme, PAGES.netloc) and link.path.startswith(PAGES.path):
            target = (ROOT / unquote(link.path[len(PAGES.path):])).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                return match[0]
            relative = quote(Path(os.path.relpath(target, source.parent)).as_posix())
        else:
            if not link.path or link.path.startswith("/") or link.scheme or link.netloc:
                return match[0]
            path = source.parent / unquote(link.path)
            if path.resolve() not in MIRRORS:
                return match[0]
            relative = link.path[:-3] + ".html"
        new = urlunsplit(("", "", relative, link.query, link.fragment))
        return f'href="{escape(new, quote=True)}"'

    return HREF.sub(replace, text)


def render(source):
    markup = source.read_text(encoding="utf-8")
    title = re.search(r"^# (.+)$", markup, re.M).group(1)
    markdown = mistune.create_markdown(renderer=Renderer(), plugins=["table"])
    fragment = rewrite_links(markdown(markup), source)
    start = os.path.relpath(ROOT / "README.html", source.parent)
    notebook = os.path.relpath(ROOT / "llm-api.html", source.parent)
    page = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>{STYLE}</style>
</head>
<body><main>
<nav><a href="{start}">Материалы вебинара</a><a href="{notebook}#tool-calls">Блокнот: вызовы инструментов</a></nav>
{fragment}
</main></body>
</html>
"""
    source.with_suffix(".html").write_text(page, encoding="utf-8-sig")


def main():
    for source in sorted(MIRRORS):
        render(source)
    notebook = ROOT / "llm-api.html"
    if notebook.exists():
        text = notebook.read_text(encoding="utf-8-sig")
        notebook.write_text(rewrite_links(text, notebook), encoding="utf-8-sig")


if __name__ == "__main__":
    main()
