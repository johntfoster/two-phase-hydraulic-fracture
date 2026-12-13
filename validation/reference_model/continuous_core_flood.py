"""Exact saturation continuity for the equal-density one-dimensional core verification."""

import argparse
from pathlib import Path

from core_flood_penalty_input import penalty_deck
from input_file import block


def continuous_deck(cells, case):
    """Add the two jump pairings of eq:core-trace-constraint to the parent EG deck."""
    text = penalty_deck(cells, 4, case)
    cell = dict(family="MONOMIAL", order="CONSTANT")
    scalar = dict(family="SCALAR", order="FIRST")
    additions = {
        "Variables": {"trace_potential": cell, "potential_gauge": scalar},
        "Materials": {
            "zero_trace_flux": dict(type="ADGenericConstantVectorMaterial",
                                    prop_names="trace_zero", prop_values="'0 0 0'"),
            "unit_trace_weight": dict(type="ADGenericConstantRankTwoTensor",
                                      tensor_name="trace_weight", tensor_values="'1 0 0 0 1 0 0 0 1'"),
        },
        "DGKernels": {},
        "Postprocessors": {"integral_trace_potential": dict(type="ElementIntegralVariablePostprocessor",
                              variable="trace_potential", execute_on="'INITIAL LINEAR TIMESTEP_END'")},
        "Kernels": {"trace_potential_gauge": {"type": "ScalarLagrangeMultiplier",
                    "variable": "trace_potential", "lambda": "potential_gauge"}},
        "ScalarKernels": {"potential_gauge": dict(type="AverageValueConstraint", variable="potential_gauge",
                                                   pp_name="integral_trace_potential", value=0)},
    }
    # A zero physical flux and unit mobility reduce the existing conservative
    # face kernel to [source]/h. Its element and neighbor signs are opposite.
    for row, field in (("trace_potential", "saturation_cell"), ("saturation_cell", "trace_potential")):
        prop = field + "_for_trace"
        additions["Materials"][prop] = dict(type="ADParsedMaterial", property_name=prop,
                                            coupled_variables=field, expression=field)
        additions["DGKernels"][row + "_trace_constraint"] = dict(
            type="ADEGPhaseMassFlux", variable=row, negative_mass_flux="trace_zero",
            pressure=prop, mobility="trace_weight", penalty=1)
    for section, objects in additions.items():
        header = f"[{section}]\n"
        if text.count(header) != 1:
            raise ValueError(f"Expected one {section} section")
        text = text.replace(header, header + "\n".join(block(k, v) for k, v in objects.items()) + "\n")
    return text


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("flood", "pulse"), required=True)
    parser.add_argument("--cells", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x") as stream:
        stream.write(continuous_deck(args.cells, args.case))
