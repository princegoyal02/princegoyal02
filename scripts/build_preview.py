"""
Build PREVIEW.html from README.md - a local, offline approximation of GitHub's
README rendering (dark theme by default, light theme toggle) with the `live`
branch URLs mapped to the local assets so every image works before publishing.

A deliberately small Markdown converter: headings, paragraphs, emphasis, links,
inline code, tables, HTML passthrough (which is most of this README).
Standard library only.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIVE = "https://raw.githubusercontent.com/Prince770445/Prince770445/live/"

CSS = """
:root { --bg:#0d1117; --fg:#e6edf3; --muted:#8b949e; --border:#30363d; --link:#58a6ff; --code:#161b22; }
body.light { --bg:#ffffff; --fg:#1f2328; --muted:#656d76; --border:#d0d7de; --link:#0969da; --code:#f6f8fa; }
* { box-sizing: border-box }
body { margin:0; background:var(--bg); color:var(--fg); font:16px/1.6 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif; }
.bar { position:sticky; top:0; z-index:9; display:flex; gap:12px; align-items:center; padding:10px 20px; background:var(--code); border-bottom:1px solid var(--border); font-size:13px; color:var(--muted) }
.bar b { color:var(--fg) }
.bar button { margin-left:auto; background:transparent; color:var(--fg); border:1px solid var(--border); border-radius:6px; padding:5px 10px; cursor:pointer }
.wrap { max-width: 1012px; margin: 24px auto; padding: 0 24px 80px; }
.markdown-body img { max-width:100%; height:auto; vertical-align:middle }
h2 { font-size:1.5em; font-weight:600; padding-bottom:.3em; border-bottom:1px solid var(--border); margin:24px 0 16px }
p { margin:0 0 16px }
a { color:var(--link); text-decoration:none } a:hover { text-decoration:underline }
code { background:var(--code); padding:.2em .4em; border-radius:6px; font:85% ui-monospace,SFMono-Regular,Consolas,monospace }
table { border-collapse:collapse; margin:0 0 16px; display:block; overflow:auto; width:max-content; max-width:100% }
th, td { border:1px solid var(--border); padding:6px 13px } th { font-weight:600 }
tr:nth-child(2n) { background:var(--code) }
details { border:1px solid var(--border); border-radius:6px; padding:8px 16px; margin:0 0 16px } summary { cursor:pointer }
sub { font-size:.8em; color:var(--muted) }
.note { font-size:12px; color:var(--muted); border:1px dashed var(--border); border-radius:6px; padding:8px 12px; margin-bottom:20px }
"""

JS = """
const b=document.body, btn=document.getElementById('mode');
btn.onclick=()=>{ b.classList.toggle('light'); btn.textContent = b.classList.contains('light') ? 'Switch to dark mode' : 'Switch to light mode'; };
"""


def inline(md: str) -> str:
    md = re.sub(r"`([^`]+)`", lambda m: f"<code>{html.escape(m.group(1))}</code>", md)
    md = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", md)
    md = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", md)
    md = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', md)
    return md


def convert(md: str) -> str:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    md = md.replace(LIVE, "")
    lines = md.splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("<"):                      # HTML block: copy until a blank line
            block = []
            while i < len(lines) and lines[i].strip():
                block.append(lines[i])
                i += 1
            out.append("\n".join(block))
            continue
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            out.append(f"<h{level}>{inline(stripped[level:].strip())}</h{level}>")
            i += 1
            continue
        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            header, body = rows[0], [r for r in rows[2:]]
            table = ["<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in header) + "</tr></thead><tbody>"]
            for r in body:
                table.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            table.append("</tbody></table>")
            out.append("".join(table))
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(("<", "#", "|")):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def main() -> None:
    body = convert((ROOT / "README.md").read_text(encoding="utf-8"))
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prince Goyal — profile preview</title><style>{CSS}</style></head>
<body>
<div class="bar"><b>PREVIEW.html</b> · local approximation of github.com/Prince770445 · nothing here is published
<button id="mode">Switch to light mode</button></div>
<div class="wrap markdown-body">
<div class="note">Live-branch images are mapped to the local <code>assets/</code> folder. On GitHub the same files are served from the <code>live</code> branch after the first workflow run. Animations (CSS/SMIL inside the SVGs) play exactly as they will on GitHub.</div>
{body}
</div>
<script>{JS}</script>
</body></html>"""
    (ROOT / "PREVIEW.html").write_text(page, encoding="utf-8")
    print(f"wrote {ROOT / 'PREVIEW.html'} ({len(page)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
