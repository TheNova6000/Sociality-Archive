"""Builds Backend-Study-Guide.pdf from the seven .md files here. Run it after editing one:  python make_pdf.py
Needs the Python package `markdown` and Microsoft Edge."""
import re
import subprocess
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """@page{size:A4;margin:16mm 15mm}body{font:10.5pt/1.5 "Segoe UI",sans-serif;color:#16202c}
section{break-before:page}section:first-child{break-before:auto}
h1{font-size:21pt;margin:0 0 8px;border-bottom:3px solid #7db9e8;padding-bottom:6px}
h2{font-size:14pt;margin:20px 0 6px;color:#1d5f96}h3{font-size:11.5pt;margin:14px 0 4px}h1,h2,h3{break-after:avoid}
table{border-collapse:collapse;width:100%;margin:8px 0}th,td{border:1px solid #c9d8e6;padding:4px 7px;text-align:left;vertical-align:top}
th{background:#e6f2fb}tr,pre{break-inside:avoid}code{font:9.3pt Consolas,monospace;background:#eef5fb;padding:1px 3px;border-radius:3px}
td:nth-child(-n+2) code{white-space:nowrap}
pre{background:#f3f8fc;border:1px solid #c9d8e6;padding:8px 10px;white-space:pre-wrap}pre code{background:none;padding:0}p{margin:7px 0}"""


def section(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\n> \*\*Guide\.\*\*.*\n", "\n", text)  # the guide line is for the folder, not for paper
    text = re.sub(r"\[([^\]]+)\]\([^)]+\.md\)", lambda m: m[1].replace(".md", "").replace("../", ""), text)  # no links on paper
    return "<section>" + markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"]) + "</section>"


body = "".join(section(p) for p in sorted(HERE.glob("[0-6]-*.md")))
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
    page = Path(work) / "guide.html"
    page.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Sociality backend study guide</title>'
                    f"<style>{CSS}</style><body>{body}</body></html>", encoding="utf-8")
    subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={work}/edge", "--no-pdf-header-footer",
                    f"--print-to-pdf={HERE / 'Backend-Study-Guide.pdf'}", page.as_uri()], check=True, capture_output=True, timeout=60)
print("Backend-Study-Guide.pdf is ready")
