"""Compare moving-solid MPI fields and independently audited work controls."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import numpy as np
from netCDF4 import Dataset, chartostring
from compare_circular_two_fluid import fields


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def moving_fields(case):
    data, times = fields(case)
    path = Path('build/reference-model/wilson-landis')/(case+'.e')
    with Dataset(path) as e:
        coordinates = [tuple(np.round(x, 10)) for x in np.stack([e['coordx'][:], e['coordy'][:]], axis=-1)]
        names = list(chartostring(e['name_nod_var'][:]))
        for v in ['ux', 'uy']:
            values = np.asarray(e[f'vals_nod_var{names.index(v)+1}'][:])
            for k, x in enumerate(coordinates): data[v, x] = values[:, k]
    with path.with_suffix('.csv').open() as f: rows = list(csv.DictReader(f))
    for i in range(9): data['modal_'+str(i), ()] = np.array([float(r['modal_'+str(i)]) for r in rows])
    return data, times


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); out = E/(args.name+'.json'); assert not out.exists()
    cases = ['circular-moving-gas-water-n2-r1', 'circular-moving-gas-water-n2-mpi2-r1', 'circular-moving-gas-water-n2-jacobian-r1']
    audits = ['circular-moving-gas-water-n2-work-r3', 'circular-moving-gas-water-n2-mpi2-work-r1', 'circular-moving-gas-water-n2-jacobian-work-r1']
    bindings = {}; sources = []; work = []
    for case, audit in zip(cases, audits):
        rp, ap = E/(case+'.json'), E/(audit+'.json'); r, a = json.loads(rp.read_text()), json.loads(ap.read_text())
        assert r['exit_code'] == 0 and a['passed']
        for d in [r, a]: assert all(sha(p) == h for p, h in d['bindings'].items())
        for p in [rp, ap]: bindings[str(p)] = sha(p)
        sources.append(r); work.append(a)
    assert len({r['library_sha256'] for r in sources}) == 1
    f0, t0 = moving_fields(cases[0]); comparisons = []
    for case in cases[1:]:
        f1, t1 = moving_fields(case); assert np.max(abs(t1-t0)) < 1e-12 and f0.keys() == f1.keys()
        errors = {str(k): float(np.max(abs(f1[k]-f0[k]))/max(1., np.max(abs(f0[k])))) for k in f0}
        maximum = max(errors.values()); assert maximum < 2e-9, (case, maximum)
        comparisons.append(dict(case=case,maximum_scaled_field_defect=maximum))
    log = next(Path(p) for p in sources[2]['bindings'] if p.endswith('/flow.log'))
    ratios = [float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log.read_text())]
    assert len(ratios) >= 3
    # The first test is at F=I, on the prescribed spectral tension/compression
    # switch. A one-sided full matrix FD is not its selected generalized Hessian.
    assert max(ratios[1:]) < 2e-6, ratios
    negative = []
    for r in work[0]['records'][1:]:
        defect = r['aggregate_weak_power_defect']; tol = work[0]['tolerances']['aggregate_weak_power']
        omit_shear = abs(defect-r['intrinsic_viscous_power_on_solid'])
        omit_exterior = abs(defect-r['exterior_power'])
        assert min(omit_shear, omit_exterior) > tol
        negative.append(dict(time=r['time'],omitted_intrinsic_shear_work_defect=omit_shear,omitted_exterior_work_defect=omit_exterior))
    for p in [Path(__file__),Path(__file__).with_name('compare_circular_two_fluid.py')]: bindings[str(p)] = sha(p)
    out.write_text(json.dumps(dict(scope=__doc__,passed_MPI_and_smooth_strain_controls=True,comparisons=comparisons,
        raw_Jacobian_Frobenius_ratios=ratios,initial_identity_switch_ratio=ratios[0],
        smooth_strain_maximum_ratio=max(ratios[1:]),smooth_strain_threshold=2e-6,
        initial_switch_status='Classical full-matrix finite difference does not pass; generalized derivative requires its own switch interpretation.',
        negative_controls=negative,bindings=bindings,
        limitations=['Two accepted advances only.','Cell/continuous ledgers and discrete numerical chemical work remain open for this moving curved fixture.',
                     'Mode/radius/mesh/time and source-exterior loading convergence are not established.']),indent=2)+'\n')
    print(out, comparisons, ratios)


if __name__ == '__main__': main()
