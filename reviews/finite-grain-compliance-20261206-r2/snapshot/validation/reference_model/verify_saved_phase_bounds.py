"""Check saved EG saturation bounds and compiled global phase inventories.

This check complements the independent constitutive and full element-flux
audit. It does not reconstruct constitutive masses or numerical face fluxes.
"""
from pathlib import Path
import argparse
import hashlib
import json

from netCDF4 import Dataset, chartostring
import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(name):
    receipt_path = Path('validation/evidence/reference-model') / (name + '.json')
    receipt = json.loads(receipt_path.read_text())
    p = receipt['parameters']
    assert receipt['exit_code'] == 0 and not p['matched']
    assert p['well_half_width'] > 0 and p['condense_solid_velocity']
    path = Path('build/reference-model') / (name + '.e')
    before = digest(path)
    with Dataset(path) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        enames = list(chartostring(mesh['name_elem_var'][:]))
        gnames = list(chartostring(mesh['name_glo_var'][:]))
        times = np.asarray(mesh['time_whole'][:])
        conn = np.asarray(mesh['connect1'][:], dtype=int) - 1
        assert conn.shape[1] == 9
        saturation = np.asarray(mesh[f'vals_nod_var{names.index("sg")+1}'][:])[:, conn[:, :4]]
        if 'saturation_cell' in enames:
            saturation += np.asarray(mesh[f'vals_elem_var{enames.index("saturation_cell")+1}eb1'][:])[:, :, None]
        xy = np.stack([mesh['coordx'][:], mesh['coordy'][:]], axis=-1)[conn[:, :4]]
        h = 6 / p['cells']
        np.testing.assert_allclose(xy.max(axis=1) - xy.min(axis=1), h, rtol=0, atol=1e-12)
        assert len(conn) == p['cells'] ** 2
        # Each Q1 shape is nonnegative and their sum is one on the cell;
        # corner extrema therefore bound the complete Q1+P0 saturation.
        bounds = [float(saturation.min()), float(saturation.max())]
        assert np.all(np.isfinite(saturation)) and bounds[0] >= -1e-10 and bounds[1] <= 1 + 1e-10
        assert np.all(np.diff(times) > 0) and abs(times[-1] - p['end']) < 1e-12
        globals_ = np.asarray(mesh['vals_glo_var'][:])
        records = {}
        for phase, kind, share in [('g', 'gas', p['gas_source_fraction']),
                                   ('w', 'water', 1-p['gas_source_fraction'])]:
            if phase == 'g' and not p['gas']:
                continue
            cell = np.asarray(mesh[f'vals_elem_var{enames.index(kind+"_mass_cell")+1}eb1'][:])
            mass = cell.sum(axis=1) * h*h
            injected = np.r_[0, np.cumsum(np.diff(times) * (times[1:] > p['dt']+1e-10))] * p['rate'] * share
            defect = float(np.max(abs(mass-mass[0]-injected)))
            reporting = float(np.max(abs(mass-globals_[:, gnames.index('mass_'+phase)])))
            assert defect < 2e-9 and reporting < 2e-9
            records[phase] = dict(initial_mass=float(mass[0]), final_mass=float(mass[-1]),
                supplied_reference_mass=float(injected[-1]), maximum_global_mass_defect=defect,
                maximum_cell_sum_vs_global_report_defect=reporting)
    assert digest(path) == before, 'Saved output changed during audit'
    return dict(case=name, steps=len(times)-1, final_time=float(times[-1]),
        execution_exit_code=receipt['exit_code'], raw_enriched_saturation_bounds=bounds,
        bound_scope='Complete Q1+P0 field on every saved quadrilateral, including all one-sided corner traces',
        phases=records, parameters=p,
        source_sha256={str(path):before, str(receipt_path):digest(receipt_path)})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='+')
    parser.add_argument('--evidence-name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model') / (args.evidence_name+'.json')
    assert not output.exists()
    result = dict(scope='Saved-field physical saturation bounds and compiled global inventory checks only; independent constitutive and full element flux audit remains separate',
        cases=[audit(name) for name in args.names], driver_sha256=digest(Path(__file__)))
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
