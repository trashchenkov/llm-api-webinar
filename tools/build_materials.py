"""Rebuild the student notebook and the slide navigation data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = (
    "intro.md", "oauth.md", "settings.py", "oauth.py", "api-text.md", "api-text.py",
    "classic-v1.py", "wrong-v2.py", "api-v2-fix.md", "classic-v2.py", "read-v2.md", "read-v2.py",
    "ai-studio-model.md", "ai-studio.py", "api-recap.md", "python-sdk.md",
    "sdk-classic.py", "sdk-studio.md", "sdk-studio.py",
    "tool-calls.md", "tool-preparation.md", "tool-example.py",
    "tool-http.md", "tool-http.py", "tool-ai-studio.py",
    "tool-ai-studio-result.md", "tool-ai-studio-result.py",
    "tool-ai-studio-reply.md", "tool-ai-studio-reply.py",
    "tool-formats.md", "tool-classic-v1.py", "tool-classic-v2.py",
    "tool-responses.py", "tool-messages.py", "transitions.md",
)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


cells = []
for section in SECTIONS:
    source = (ROOT / "notebook" / section).read_text(encoding="utf-8")
    stem, ext = section.split(".")
    cell = {"id": f"{stem}-{ext}", "cell_type": "markdown" if ext == "md" else "code",
            "metadata": {}, "source": source.splitlines(keepends=True)}
    if ext == "py":
        compile(source, section, "exec")
        cell.update(execution_count=None, outputs=[])
    cells.append(cell)

write_json(ROOT / "llm-api.ipynb", {
    "cells": cells,
    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
    "nbformat": 4, "nbformat_minor": 5,
})

route = json.loads((ROOT / "route.json").read_text(encoding="utf-8"))
readme = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
assert len({x["id"] for x in route}) == len(route)
for route_item in route:
    slug = route_item["title"].lower().replace(" ", "-")
    assert f"### {route_item['title']}" in readme, f"Missing README heading for {slug}"
    anchor = f'<a name="{route_item["id"]}"></a>'
    if route_item["id"] != slug:
        assert readme.count(anchor) == 1, f"Missing or duplicate README anchor for {slug}"
    github_file, _, github_anchor = route_item["github"].partition("#")
    github_page = (ROOT / github_file).read_text(encoding="utf-8").splitlines()
    if github_anchor:
        assert any(
            line.lstrip("# ").lower().replace(" ", "-") == github_anchor
            for line in github_page if line.startswith("# ")
            or line.startswith("## ") or line.startswith("### ")
        ), f"Missing GitHub heading: {route_item['github']}"
    target = ROOT / route_item["file"]
    assert target.is_file(), f"Missing target: {target}"
    view, _, fragment = route_item["view"].partition("#")
    assert view == target.relative_to(ROOT).with_suffix(".html").as_posix()
    if fragment:
        if target.suffix == ".ipynb":
            content = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "markdown")
            assert f'<a name="{fragment}"></a>' in content, f"Missing notebook anchor: {fragment}"
        else:
            content = target.read_text(encoding="utf-8")
            assert f'<a name="{fragment}"></a>' in content, f"Missing Markdown anchor: {fragment}"
write_json(ROOT / "slides" / "material-links.json", {x["id"]: x for x in route})
