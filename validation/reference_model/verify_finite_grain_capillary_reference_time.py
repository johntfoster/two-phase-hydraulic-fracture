"""Tight-time replay and chemical-potential check of the finite-grain reference."""
from pathlib import Path
import argparse
import hashlib
import json
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
import finite_grain_capillary_reference as reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', required=True); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    assert not output.exists()
    source = E/(args.reference+'.json'); report = json.loads(source.read_text()); assert report['passed']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p, h in report['bindings'].items(): assert sha(p) == h, p
    artifact = Path(report['artifact']); assert sha(artifact) == report['artifact_sha256']
    with np.load(artifact) as f:
        cells = int(f['cells']); times = f['times'].copy()
        old = {k: f[k].copy() for k in ['phi', 'gas_volume', 'S', 'pw', 'pg', 'qg', 'qw']}
    original = reference.solve_ivp
    def tight(*args, **kwargs):
        kwargs.update(rtol=1e-12, atol=1e-14)
        return original(*args, **kwargs)
    reference.solve_ivp = tight
    result = reference.solve(cells, times)
    errors = {k: float(np.max(abs(result[k]-old[k]))) for k in old}
    phi = old['phi'][::32, ::5]; gas = old['gas_volume'][::32, ::5]
    h = 1e-25
    def energy(phi, gas):
        z = np.log((1-phi)/reference.PHI_S0)
        return reference.PHI_S0**2*z*z/(2*reference.C)+reference.CURVATURE*gas*gas/(2*phi)
    chemical = reference.state(phi, gas)
    pg = np.imag(energy(phi+1j*h, gas+1j*h))/h
    pw = np.imag(energy(phi+1j*h, gas))/h
    chemical_error = float(max(np.max(abs(pg-chemical['pg'])), np.max(abs(pw-chemical['pw']))))
    passed = (errors['S'] < 1e-8 and max(errors['pw'], errors['pg']) < 1e-9
              and max(errors['qg'], errors['qw']) < 1e-8 and chemical_error < 1e-12
              and result['phase_mass_defect'] < 1e-11 and result['maximum_relative_semidiscrete_work_defect'] < 1e-8)
    paths = [Path(__file__), Path(reference.__file__), source, artifact]
    output.write_text(json.dumps(dict(scope=__doc__, passed=bool(passed), cells=cells,
        tighter_tolerances=dict(rtol=1e-12, atol=1e-14), maximum_absolute_time_replay_differences=errors,
        maximum_chemical_potential_error=chemical_error,
        tighter_phase_mass_defect=result['phase_mass_defect'],
        tighter_semidiscrete_work_defect=result['maximum_relative_semidiscrete_work_defect'],
        MOOSE_or_fracture_verified=False, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(output, passed, errors, chemical_error, flush=True)
    assert passed, 'Preserve failed reference accuracy control.'


if __name__ == '__main__':
    main()
