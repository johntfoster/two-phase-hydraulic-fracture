#!/usr/bin/env python3
"""Render the active LaTeX manuscript to an HTML fragment for the companion site.

Run locally (needs TeX Live with tex4ht and poppler's pdftocairo) after the PDF
build has produced build/main.aux and build/main.bbl:

    latexmk -lualatex -outdir=build main.tex
    python3 site/render_manuscript.py

Writes, under site/manuscript/ (committed, so CI needs no TeX):
  body.html   the manuscript body; display equations are wrapped in
              <div class="eqblock" id="eq:..."> blocks and every label carries an
              element id equal to its LaTeX label
  meta.json   title, author, label -> number map, figure list, MathJax macros
  fig/*.png   figures rasterized from the build PDFs

Equation numbers are taken from the PDF build's main.aux and inserted as \\tag,
so the HTML numbering always matches the PDF.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "manuscript"
AUX = ROOT / "build" / "main.aux"
BBL = ROOT / "build" / "main.bbl"


def active_sections(main: str) -> list[str]:
    """Return section files reachable from main.tex through \\input."""
    seen: list[str] = []

    def walk(text: str) -> None:
        for name in re.findall(r"\\input\{([^}]+)\}", text):
            if name == "defs" or name in seen:
                continue
            seen.append(name)
            walk((ROOT / f"{name}.tex").read_text())

    walk(main)
    return seen


def aux_labels() -> dict[str, str]:
    labels = {}
    for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", AUX.read_text()):
        labels[m.group(1)] = m.group(2)
    return labels


def braced(text: str, start: int) -> tuple[str, int]:
    """Return the contents of the brace group opening at text[start]."""
    assert text[start] == "{"
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1 : i], i + 1
    raise ValueError("unbalanced braces")


def mathjax_macros(defs: str) -> dict[str, object]:
    macros: dict[str, object] = {"bm": ["\\boldsymbol{#1}", 1]}
    for m in re.finditer(r"\\DeclareMathOperator\{\\(\w+)\}\{(\w+)\}", defs):
        macros[m.group(1)] = f"\\operatorname{{{m.group(2)}}}"
    for m in re.finditer(r"\\newcommand\{\\(\w+)\}(?:\[(\d)\])?", defs):
        body, _ = braced(defs, m.end())
        macros[m.group(1)] = [body, int(m.group(2))] if m.group(2) else body
    return macros


def rasterize(spec: str, opts: str, stage: Path, fig_out: Path) -> str:
    src = ROOT / spec
    page = re.search(r"page=(\d+)", opts or "")
    page_no = int(page.group(1)) if page else 1
    stem = src.stem + (f"-p{page_no}" if page else "")
    png = fig_out / f"{stem}.png"
    if not png.exists() or png.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(
            ["pdftocairo", "-png", "-r", "170", "-f", str(page_no), "-l", str(page_no),
             "-singlefile", str(src), str(png.with_suffix(""))],
            check=True,
        )
    shutil.copy(png, stage / "fig" / png.name)
    subprocess.run(["extractbb", png.name], cwd=stage / "fig", check=True)
    return f"fig/{png.name}"


def prepare_source(text: str, labels: dict[str, str], stage: Path, figures: list) -> str:
    # Equation numbers from the PDF build, so MathJax shows identical tags.
    def tag(m: re.Match) -> str:
        label = m.group(1)
        number = labels.get(label)
        return (f"\\tag{{{number}}}\\label{{{label}}}" if number else m.group(0))

    text = re.sub(r"\\label\{(eq:[^}]+)\}", tag, text)

    # Non-equation labels: leave a stable element id for site anchors.
    text = re.sub(
        r"\\label\{((?:sec|fig|tab|app):[^}]+)\}",
        lambda m: f"\\label{{{m.group(1)}}}\\HCode{{<span class=\"lbl\" id=\"{m.group(1)}\"></span>}}",
        text,
    )

    def graphic(m: re.Match) -> str:
        path = rasterize(m.group(2), m.group(1), stage, OUT / "fig")
        figures.append({"source": m.group(2), "png": path})
        opts = re.sub(r"page=\d+,?", "", m.group(1) or "").strip(",")
        return f"\\includegraphics[{opts}]{{{path}}}" if opts else f"\\includegraphics{{{path}}}"

    return re.sub(r"\\includegraphics(?:\[([^\]]*)\])?\{([^}]+\.pdf)\}", graphic, text)


CFG = r"""\Preamble{xhtml,mathjax,charset=utf-8,fn-in}
\begin{document}
\EndPreamble
"""


def postprocess(raw: str, title: str) -> str:
    body = re.search(r"<body[^>]*>(.*)</body>", raw, re.S).group(1)
    # tex4ht prints the title block itself; the site template supplies it.
    start = body.find('<div \nclass="abstract"')
    if start < 0:
        start = re.search(r'<div\s+class="abstract"', body).start()
    body = body[start:]
    for lig, plain in {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl"}.items():
        body = body.replace(lig, plain)
    body = re.sub(r"^\s*<!--l\. \d+-->", "", body, flags=re.M)

    # Pull each display equation out of its paragraph into an anchored block.
    def eqblock(m: re.Match) -> str:
        math = m.group(0)
        label = re.search(r"\\label \{([^}]+)\}", math)
        ident = f' id="{label.group(1)}" data-label="{label.group(1)}"' if label else ""
        return f'</p><div class="eqblock"{ident}>{math}</div><p class="cont">'

    body = re.sub(r"\\begin \{equation\}.*?\\end \{equation\}", eqblock, body, flags=re.S)
    body = re.sub(r'<p class="(?:cont|noindent|indent)"\s*>\s*</p>', "", body)
    body = re.sub(r"\n\s*\n+", "\n", body)
    body = "\n".join(line.rstrip() for line in body.split("\n")).strip() + "\n"
    return body


def main() -> int:
    for need in (AUX, BBL):
        if not need.exists():
            print(f"missing {need.relative_to(ROOT)}; build the PDF first", file=sys.stderr)
            return 1
    main_tex = (ROOT / "main.tex").read_text()
    labels = aux_labels()
    sections = active_sections(main_tex)
    title = re.search(r"\\title\{([^}]*)\}", main_tex).group(1)
    author = re.search(r"\\author\{([^}]*)\}", main_tex).group(1)
    abstract_tex = ""

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fig").mkdir(exist_ok=True)
    figures: list = []
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        (stage / "fig").mkdir()
        (stage / "sections").mkdir()
        shutil.copy(ROOT / "defs.tex", stage / "defs.tex")
        shutil.copy(BBL, stage / "main.bbl")
        for name in sections:
            text = (ROOT / f"{name}.tex").read_text()
            (stage / f"{name}.tex").write_text(prepare_source(text, labels, stage, figures))
        eqnums = "".join(
            f"\\expandafter\\def\\csname eqnum@{k}\\endcsname{{{v}}}\n"
            for k, v in labels.items() if k.startswith("eq:")
        )
        (stage / "eqnums.tex").write_text(eqnums)
        wrapper = main_tex.replace("\\usepackage{fontspec,microtype}\n", "")
        wrapper = wrapper.replace(
            "\\input{defs}",
            "\\input{defs}\n\\input{eqnums}\n"
            "\\renewcommand{\\eqref}[1]{\\HCode{<a class=\"eqref\" href=\"\\##1\">}"
            "(\\csname eqnum@#1\\endcsname)\\HCode{</a>}}\n",
            1,
        )
        (stage / "main.tex").write_text(wrapper)
        (stage / "html.cfg").write_text(CFG)
        log = subprocess.run(
            ["htlatex", "main.tex", "html.cfg", " -cunihtf -utf8", "", "-interaction=nonstopmode"],
            cwd=stage, capture_output=True, text=True,
        )
        html_file = stage / "main.html"
        if not html_file.exists():
            print(log.stdout[-4000:], file=sys.stderr)
            return 1
        errors = re.findall(r"^! .*", (stage / "main.log").read_text(errors="replace"), re.M)
        body = postprocess(html_file.read_text(errors="replace"), title)
        unresolved = body.count("??")

    (OUT / "body.html").write_text(body)
    shutil.copy2(ROOT / "build" / "main.pdf", OUT / "main.pdf")
    defs = (ROOT / "defs.tex").read_text()
    meta = {
        "title": title,
        "author": author,
        "sections": sections,
        "labels": labels,
        "figures": figures,
        "macros": mathjax_macros(defs),
        "source_sha256": hashlib.sha256(
            "".join((ROOT / f"{s}.tex").read_text() for s in sections).encode()
        ).hexdigest(),
        "tex_errors": errors,
        "unresolved_references": unresolved,
    }
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    nblocks = body.count('class="eqblock"')
    print(f"wrote {OUT.relative_to(ROOT)}: {len(body)} bytes, {len(figures)} figures, "
          f"{nblocks} equation blocks, {len(errors)} TeX errors, "
          f"{unresolved} unresolved references")
    return 0


if __name__ == "__main__":
    sys.exit(main())
