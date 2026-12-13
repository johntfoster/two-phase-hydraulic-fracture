"""Compare only completed, fully audited matched two-fluid entropy-penalty runs.

Raw saturation traces, fields and iteration counts are sensitivity evidence;
they do not establish propagation or physical opening resolution.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import numpy as np
from netCDF4 import Dataset, chartostring
from fracture_entropy_penalty_input import inspect as inspect_penalties, penalty_deck
from both_phase_entropy_contract import verify as verify_entropy_contract
from transverse_mesh import rectangular_layout, reference_shapes


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bound_record(path):
    record = json.loads(path.read_text())
    for source, digest in record['bindings'].items():
        assert sha(source) == digest, source
    return record


def accepted(case):
    E = Path('validation/evidence/reference-model')
    receipt = E/(case+'.json')
    run = bound_record(receipt)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    paths = [receipt]
    for suffix, marker in [('transfer', 'passed'), ('domain', 'passed'), ('mass', 'passed'),
                           ('damage-ledger', 'normal_cone_ledger_passed'),
                           ('constrained-work', 'passed'), ('fluid-work', 'passed'),
                           ('fluid-constraint-work', 'passed')]:
        path = E/(case+'-'+suffix+'-r1.json')
        record = bound_record(path)
        assert record['case'] == case and record[marker], path
        paths.append(path)
    return run, paths


def read_fields(case, parameters):
    path = Path('build/reference-model')/(case+'.e')
    with Dataset(path) as f:
        names = list(chartostring(f['name_nod_var'][:]))
        enames = list(chartostring(f['name_elem_var'][:]))
        conn = np.asarray(f['connect1'][:], int)-1
        X = np.column_stack([f['coordx'][:], f['coordy'][:]])[conn]
        times = np.asarray(f['time_whole'][:])
        nodal = {name:np.asarray(f[f'vals_nod_var{names.index(name)+1}'][:])
                 for name in ['ux', 'uy', 'd', 'pw', 'sg', 'vgx', 'vgy', 'vwx', 'vwy']}
        elem = {name:np.asarray(f[f'vals_elem_var{enames.index(name)+1}eb1'][:])
                for name in ['pressure_cell', 'saturation_cell', 'entropy_viscosity_g',
                             'entropy_viscosity_w', 'entropy_viscosity']}
    entropy_contract = verify_entropy_contract(case, parameters, elem)
    layout = rectangular_layout(X)
    jump_g = np.zeros(len(times))
    jump_w = np.zeros(len(times))
    identity_error = 0.
    for (i,j), left in layout['grid'].items():
        for axis, key in [(0, (i+1,j)), (1, (i,j+1))]:
            if key not in layout['grid']:
                continue
            right = layout['grid'][key]
            for z in [-1., 1., *np.polynomial.legendre.leggauss(4)[0]]:
                ql = reference_shapes(X[left], 1 if axis == 0 else z, z if axis == 0 else 1)[2]
                qr = reference_shapes(X[right], -1 if axis == 0 else z, z if axis == 0 else -1)[2]
                sl = nodal['sg'][:, conn[left,:4]]@ql+elem['saturation_cell'][:,left]
                sr = nodal['sg'][:, conn[right,:4]]@qr+elem['saturation_cell'][:,right]
                jump_g = np.maximum(jump_g, abs(sl-sr))
                jump_w = np.maximum(jump_w, abs((1-sl)-(1-sr)))
                identity_error = max(identity_error, float(np.max(abs(sl-sr-
                    (elem['saturation_cell'][:,left]-elem['saturation_cell'][:,right])))))
    assert identity_error < 1e-14
    raw_s = nodal['sg'][:, conn[:,:4]]+elem['saturation_cell'][:,:,None]
    physical_p = nodal['pw'][:, conn[:,:4]]+elem['pressure_cell'][:,:,None]
    return dict(path=path, X=X, conn=conn, times=times, nodal=nodal, elem=elem,
                saturation=raw_s, pressure=physical_p, gas_jump=jump_g, water_jump=jump_w,
                trace_jump_enrichment_identity_error=identity_error, entropy_contract=entropy_contract)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cases', nargs=3, default=['both-phase-ev-gas-water-n24-four-step-r1',
        'both-phase-ev-gas-water-n24-entropy100-r1', 'both-phase-ev-gas-water-n24-entropy1000-r1'])
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    records, bindings, baseline = [], {}, None
    for expected_penalty, case in zip([4, 100, 1000], args.cases):
        run, paths = accepted(case)
        deck = Path('.agent-runtime/reference-model')/case/'flow.i'
        text = deck.read_text()
        info = inspect_penalties(text)
        assert info['entropy_penalty'] == expected_penalty
        fields = read_fields(case, run['parameters'])
        if baseline is None:
            baseline = fields
            baseline_input = text
            baseline_library = run['library_sha256']
        else:
            assert penalty_deck(text, 4) == baseline_input
            assert run['library_sha256'] == baseline_library
            for key in ('X', 'conn', 'times'):
                np.testing.assert_array_equal(fields[key], baseline[key])
        assert abs(fields['times'][-1]-run['parameters']['end']) < 1e-12
        history = Path('build/reference-model')/(case+'.csv')
        with history.open() as stream:
            rows = list(csv.DictReader(stream))
        np.testing.assert_allclose([float(r['time']) for r in rows], fields['times'], rtol=0, atol=1e-12)
        log = Path('.agent-runtime/reference-model')/case/(case+'.log')
        source_log = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
        records.append(dict(case=case, entropy_penalty=expected_penalty, pressure_penalty=4,
            time=fields['times'].tolist(), time_seconds=(fields['times']*run['parameters']['unit_scales_SI']['time']).tolist(),
            maximum_raw_gas_trace_jump_by_time=fields['gas_jump'].tolist(),
            maximum_raw_water_trace_jump_by_time=fields['water_jump'].tolist(),
            raw_saturation_bounds=[float(fields['saturation'].min()), float(fields['saturation'].max())],
            trace_jump_enrichment_identity_error=fields['trace_jump_enrichment_identity_error'],
            entropy_contract=fields['entropy_contract'],
            maximum_saturation_difference_from_penalty4=float(np.max(abs(fields['saturation']-baseline['saturation']))),
            maximum_pressure_difference_from_penalty4=float(np.max(abs(fields['pressure']-baseline['pressure']))),
            maximum_nodal_field_differences_from_penalty4={k:float(np.max(abs(v-baseline['nodal'][k]))) for k,v in fields['nodal'].items()},
            nonlinear_iterations=[int(float(r['nonlinear_iterations'])) for r in rows],
            linear_iterations=[int(float(r['linear_iterations'])) for r in rows],
            line_search_shrink_messages=source_log.count('shrinking lambda'),
            failed_nonlinear_attempts=source_log.count('Solve Did NOT Converge!'),
            maximum_shared_entropy_viscosity_by_time=fields['elem']['entropy_viscosity'].max(axis=1).tolist()))
        paths += [deck, history, log, fields['path']]
        bindings.update({str(p):sha(p) for p in paths})
    for p in [Path(__file__), Path(__file__).with_name('fracture_entropy_penalty_input.py'),
              Path(__file__).with_name('both_phase_entropy_contract.py'),
              Path(__file__).with_name('both_phase_entropy_forms.py'),
              Path(__file__).with_name('transverse_mesh.py')]:
        bindings[str(p)] = sha(p)
    result = dict(passed=True, scope=__doc__, records=records, all_phase_mass_and_work_gates_passed=True,
        physical_material_and_solver_controls_matched=True, fracture_trace_continuity_imposed=False,
        propagation_or_physical_opening_resolution_verified=False, bindings=bindings)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
