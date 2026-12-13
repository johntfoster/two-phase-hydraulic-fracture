"""Run the unit-density core and smooth transport checks with exact saturation continuity."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

import numpy as np

from buckley_leverett import CoreFlood
from check_core_flood_penalty import check
from continuous_core_flood import continuous_deck
from verify_core_flood import read


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True)
    parser.add_argument("--app", type=Path, required=True)
    parser.add_argument("--reuse", action="store_true", help="Audit existing decks, histories and solver logs")
    args = parser.parse_args()
    app = args.app.resolve()
    library = (app.parent / "lib/libfour_phase_fracture-opt.so.0").resolve()
    lib_hash = sha(library)
    folder = Path(".agent-runtime/reference-model") / args.name
    folder.mkdir(exist_ok=args.reuse)
    out = Path("validation/evidence/reference-model") / (args.name + ".json")
    if out.exists():
        raise FileExistsError(out)
    floods, pulses = [], []
    for case in ("flood", "pulse"):
        for cells in (16, 32, 64):
            label = f"{args.name}-{cells}" if case == "flood" else f"{args.name}-pulse-{cells}"
            base = Path("build/reference-model") / label
            deck, log = folder / (label + ".i"), folder / (label + ".log")
            expected = continuous_deck(cells, case)
            if args.reuse:
                assert deck.read_text() == expected, deck
            else:
                if base.with_suffix(".e").exists():
                    raise FileExistsError(base)
                deck.write_text(expected)
                command = [str(app), "-i", str(deck), "--n-threads=1", "Outputs/file_base=" + str(base)]
                with log.open("x") as stream:
                    subprocess.run(command, check=True, stdout=stream, stderr=subprocess.STDOUT,
                                   env=dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"))
            record = check(base, case, 4)
            assert "shared_maximum" in record["sensor"]
            record["bindings"] = {str(p): sha(p) for p in (deck, log, base.with_suffix(".e"), base.with_suffix(".csv"))}
            if case == "pulse":
                record["densities"] = [1., 1.]
                pulses.append(record)
            else:
                times, _, fields, _ = read(base)
                half, = np.flatnonzero(np.isclose(times, .5, rtol=0, atol=1e-12))
                slopes = np.diff(fields["S"][half][:, [0, -1]], axis=1)
                record.update(saturation_L1_at_half_time=record["L1"], pressure_max_error_at_half_time=record["pressure_max_error"],
                              largest_upward_increment_at_half_time=float(np.maximum(slopes, 0.).max()))
                floods.append(record)
    rates = np.log2(np.array([p["L2"] for p in pulses[:-1]]) / [p["L2"] for p in pulses[1:]])
    assert min(rates) > 1.8, rates
    assert all(fine["L1"] < coarse["L1"] and
               abs(fine["breakthrough"] - CoreFlood().breakthrough) < abs(coarse["breakthrough"] - CoreFlood().breakthrough)
               for coarse, fine in zip(floods, floods[1:]))
    assert sha(library) == lib_hash
    sources = [Path(__file__).with_name(s + ".py") for s in (
        "continuous_core_flood", "core_flood_penalty_input", "core_flood", "verify_explicit_grain_core_flood",
        "verify_continuous_core_flood", "check_core_flood_penalty", "verify_core_flood", "phase_entropy", "buckley_leverett")]
    receipt = dict(passed=True, scope=__doc__, fixed_damage=0, K_s=1e14, explicit_beta_s=1e-14,
                   legend_method="Constrained EG", reference_breakthrough=CoreFlood().breakthrough,
                   records=floods, cases=pulses, smooth_L2_orders=rates.tolist(), library_sha256=lib_hash,
                   bindings={str(p): sha(p) for p in [*sources, app, library]})
    with out.open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
