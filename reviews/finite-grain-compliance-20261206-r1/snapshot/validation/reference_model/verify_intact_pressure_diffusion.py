"""Confined intact-water storage and Darcy diffusion scales for physical inputs.

Linearize the active mineral equation and water mass at zero load and fixed F.
This is a matrix timescale estimate, not a prediction of a coupled fracture
trajectory. The physical grain compliance and both phase viscosities are kept.
"""
from dataclasses import asdict, replace
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

from fracture_case_data import CaseData, Scales
from damaged_grain_reference import evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model')/args.name; runtime.mkdir(exist_ok=False)
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json'); assert not receipt.exists()
    baseline = CaseData(); tight = replace(baseline, permeability=1e-18)
    before = asdict(baseline); after = asdict(tight)
    assert [key for key in before if before[key] != after[key]] == ['permeability']
    C = (baseline.solid_fraction-baseline.K/baseline.K_s)/baseline.K_s
    storage = C+(1-baseline.solid_fraction)/baseline.water_bulk
    data = baseline.reference_data(); errors = []
    for h in [100., 1000., 10000.]:
        states = [evaluate(np.eye(3), 0., np.zeros(3), p, 0., data, 1/baseline.K_s)
                  for p in [-h, h]]
        derivative = (states[1]['masses'][1]-states[0]['masses'][1])/(2*h*baseline.densities[2])
        error = abs(derivative-storage)/storage; assert error < 2e-6
        errors.append(dict(pressure_increment_Pa=h, numerical_storage_per_Pa=derivative,
                           relative_error=error))
    records = []
    for k in [baseline.permeability, 1e-16, tight.permeability]:
        diffusivity = k/(baseline.water_viscosity*storage)
        records.append(dict(permeability_m2=k, confined_intact_diffusivity_m2_per_s=diffusivity,
            diffusion_length_at200ms_m=float(np.sqrt(.2*diffusivity)),
            full6mm_length_squared_over_diffusivity_s=.006**2/diffusivity))
    case_path = runtime/'tight-matrix-SI.json'
    case_path.write_text(json.dumps(after, indent=2)+'\n')
    normalized = tight.nondimensional(Scales())
    assert normalized.permeability == tight.permeability/Scales().length**2
    paths = [Path(__file__), Path(__file__).with_name('fracture_case_data.py'),
             Path(__file__).with_name('damaged_grain_reference.py'),
             Path(__file__).with_name('model.py'), case_path]
    receipt.write_text(json.dumps(dict(scope=__doc__, passed=True,
        zero_load_fixed_deformation_storage_per_Pa=storage, derivative_relative_gate=2e-6,
        derivative_checks=errors, records=records, new_case_data=str(case_path),
        physical_beta_s_per_Pa=1/baseline.K_s, only_changed_SI_property='permeability',
        new_case_normalized=asdict(normalized), propagation_verified=False,
        bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(receipt, records, flush=True)


if __name__ == '__main__':
    main()
