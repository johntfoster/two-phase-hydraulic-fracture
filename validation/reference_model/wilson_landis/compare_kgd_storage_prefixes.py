"""Compare solved matrix-storage prefixes at a matched injected volume.

The baseline fields are linearly interpolated between documented saved states.
This diagnostic does not provide a time-convergence estimate or KGD acceptance.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from circular_kgd_fields import basis
from capture_wl_diagnostic_states import sha, witnesses


def areas(points, conn):
    X = points[conn]
    result = np.zeros(len(conn))
    z, w = np.polynomial.legendre.leggauss(3)
    for xi, wx in zip(z, w):
        for eta, wy in zip(z, w):
            G = basis(xi, eta)[1][0]
            jac = np.einsum('eni,nj->eij', X, G)
            det = np.linalg.det(jac)
            assert det.min() > 0
            result += wx * wy * det
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline-capture', required=True)
    parser.add_argument('--low-storage-capture', required=True)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E / (a.name + '.json')
    assert not out.exists()
    captures = [E/(name+'.json') for name in [a.baseline_capture, a.low_storage_capture]]
    base, low = [json.loads(path.read_text()) for path in captures]
    for capture in [base, low]:
        assert capture['passed']
        for path, digest in capture['bindings'].items():
            assert sha(path) == digest, path
    pb, pl = base['parameters'], low['parameters']
    for key in ['G', 'K', 'Gc', 'ell_s', 'spacing', 'radius', 'core_x_edges', 'core_y_edges',
                'water_bulk', 'beta_s', 'viscosity', 'permeability', 'source_quarter_rate',
                'opening_scale', 'printed_trace', 'apparent_viscosity_geometry', 'cutoff_stretch']:
        assert pb[key] == pl[key], key
    assert base['source_worker_witnesses_before_and_after']['workers'][0]['library_sha256'] == low['source_worker_witnesses_before_and_after']['workers'][0]['library_sha256']
    f = np.load(low['packet'])
    t = float(f['times'][-1])
    R = Path('.agent-runtime/reference-model/wilson-landis') / base['source_case']
    handle = json.loads((R/'handle.json').read_text())
    app = Path(pb['app']).resolve()
    library = sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')
    before = witnesses(handle, app, library, pb['mpi_ranks'])
    original = Path('build/reference-model/wilson-landis')/(base['source_case']+'.e')
    digest = sha(original)
    with Dataset(original) as fields:
        times = np.asarray(fields['time_whole'][:])
        right = int(np.searchsorted(times, t))
        assert 0 < right < len(times)
        left = right - 1
        theta = float((t-times[left])/(times[right]-times[left]))
        conn = np.asarray(fields['connect1'][:], int)-1
        points = np.column_stack([fields['coordx'][:], fields['coordy'][:]])
        assert np.array_equal(conn, f['connectivity']) and np.array_equal(points, f['points'])
        en = list(map(str, chartostring(fields['name_elem_var'][:])))
        nn = list(map(str, chartostring(fields['name_nod_var'][:])))
        masses = fields['vals_elem_var'+str(en.index('water_mass_cell')+1)+'eb1']
        initial = np.asarray(masses[0])
        final = (1-theta)*np.asarray(masses[left])+theta*np.asarray(masses[right])
        damage = np.asarray(fields['vals_nod_var'+str(nn.index('d')+1)][0])
        gn = list(map(str, chartostring(fields['name_glo_var'][:])))
        g = np.asarray(fields['vals_glo_var'][[left, right]])
        pin = (g[:,gn.index('pressure_continuous')]+g[:,gn.index('pressure_enrichment')])/pb['sigma0']
    assert sha(original) == digest and witnesses(handle, app, library, pb['mpi_ranks']) == before
    dv = areas(points, conn)
    expected = pb['source_quarter_rate']*t
    records = []
    for label, p, d, delta, pressure in [
        ('baseline', pb, damage, (final-initial)*dv, float((1-theta)*pin[0]+theta*pin[1])),
        ('low_storage', pl, f['nodal_d'][0], (f['cell_water_mass_cell'][-1]-f['cell_water_mass_cell'][0])*dv,
         float((f['global_values'][-1,list(f['global_names']).index('pressure_continuous')]+
                f['global_values'][-1,list(f['global_names']).index('pressure_enrichment')])/pl['sigma0']))]:
        matrix = np.max(d[conn[:,:4]], axis=1) <= .1
        records.append(dict(label=label,reference_storage=p['reference_storage'],
            reference_porosity=1-p['reference_solid_fraction'],intact_B=p['intact_B'],
            pressure_over_sigma0=pressure, initially_intact_fraction_of_injection=float(delta[matrix].sum()/expected),
            global_volume_defect=float(delta.sum()-expected)))
    result = dict(diagnostic_completed=True, scope=__doc__, time=t,
        comparison_injected_volume=t*pb['Q_full_per_unit_height']/pb['opening_scale']/pb['ell0']**2,
        baseline_source_state_indices=[left,right], baseline_source_times=times[[left,right]].tolist(),
        baseline_interpolation_weight=theta, interpolation_error_estimated=False,
        baseline_exodus_sha256_at_comparison=digest, baseline_worker_witnesses=before,
        records=records, KGD_agreement_verified=False, complete_work_audits=False,
        bindings={str(path):sha(path) for path in [Path(__file__), *captures, Path(low['packet']),
            Path(__file__).with_name('circular_kgd_fields.py'), Path(__file__).with_name('capture_wl_diagnostic_states.py')]})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, json.dumps(records), flush=True)


if __name__ == '__main__':
    main()
