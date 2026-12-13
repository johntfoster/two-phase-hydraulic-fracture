"""Per-repository settings for the companion-site tools, read from site/site.json.

Everything specific to one paper lives in site/site.json and site/data/*.json;
the scripts in site/ and site/static/ are the same in every repository.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

DEFAULTS = {
    "repository": "",
    "brand": "Companion site",
    "main_tex": "main.tex",
    "macros_tex": "defs.tex",
    "bib": "all.bib",
    "build_dir": "build",
    "html_drop_preamble_lines": [],
    "equation_label_prefix": "eq:",
    "code": {"name": "Implementation", "label": "CODE",
             "description": "the implementing source at the line that evaluates the equation",
             "dirs": [], "suffixes": [], "exclude": ["/build/"], "extra": []},
    "examples_dir": "examples",
    "examples_intro": "Each example below has a page with the complete recipe and every file it uses.",
    "examples_setup_note": "",
    "output": ".agent-runtime/site",
}


def load() -> dict:
    cfg = json.loads(json.dumps(DEFAULTS))
    path = SITE / "site.json"
    if path.exists():
        user = json.loads(path.read_text())
        code = {**cfg["code"], **user.pop("code", {})}
        cfg.update(user)
        cfg["code"] = code
    return cfg


CONFIG = load()
