"""Generate an intact core-flood or smooth-pulse input with a specified EG saturation penalty."""

import argparse
import math
from pathlib import Path
import re

from input_file import block, section
from verify_explicit_grain_core_flood import current_deck


def penalty_deck(cells, penalty, case):
    if cells < 2 or not math.isfinite(penalty) or penalty <= 0:
        raise ValueError("Use at least two cells and a finite positive saturation penalty.")
    if case not in ("flood", "pulse"):
        raise ValueError("Choose the flood or pulse fixture.")
    text = current_deck(cells)
    # Only the symmetric entropy-diffusion faces share this multiplier.
    face = r"(^    type = ADEGEntropyDiffusionFace\n(?:    [^\n]+\n)*?    penalty = )4$"
    coefficient = str(int(penalty)) if float(penalty).is_integer() else str(penalty)
    text, count = re.subn(face, lambda match: match[1] + coefficient, text, flags=re.M)
    if count != 4:
        raise ValueError(f"Expected four continuous and cell entropy face rows, found {count}.")
    if case == "pulse":
        initial = block("profile", dict(type="FunctionIC", variable="saturation", function="profile"))
        profile = block("profile", {
            "type": "ParsedFunction",
            "expression": "'if(x>0.2 & x<0.8,0.9-0.15*sin(pi*(x-0.2)/0.6)^4,0.9)'",
        })
        text = text.replace(block("saturation", {"initial_condition": 0.1}), block("saturation", {}), 1)
        text = text.replace("[Functions]\n", section("ICs", [initial]) + "[Functions]\n" + profile + "\n", 1)
        text = text.replace("  end_time = 1.0\n", "  end_time = 0.0625\n", 1)
        text = text.replace(f"  dt = {0.2/cells}\n", f"  dt = {4/cells**2}\n", 1)
    return text


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("flood", "pulse"), required=True)
    parser.add_argument("--cells", required=True, type=int)
    parser.add_argument("--entropy-penalty", required=True, type=float)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    deck = penalty_deck(args.cells, args.entropy_penalty, args.case)
    with args.output.open("x") as output:
        output.write(deck)
