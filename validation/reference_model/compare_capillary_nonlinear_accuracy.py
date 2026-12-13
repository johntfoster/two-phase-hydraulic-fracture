"""Report a controlled nonlinear-accuracy change and its original work gates.

Require exact physical input identity and passed original auditors on the
more accurate history. Report saved-field differences without inventing a
new field-acceptance tolerance for the failed baseline.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    r = json.loads(Path(path).read_text())
    for item, digest in r.get('bindings', {}).items():
        assert sha(item) == digest, item
    return r


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline')
    parser.add_argument('accurate')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    receipts = [E/(case+'.json') for case in [args.baseline,args.accurate]]
    runs = [checked(path) for path in receipts]
    assert all(r['exit_code'] == 0 and r['all_ranks_library_verified'] for r in runs)
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    for key in ['material','gas','dt','end','rate','prepared_from','quadrature_order']:
        assert runs[0]['parameters'][key] == runs[1]['parameters'][key], key
    decks = [Path(r['command'][r['command'].index('-i')+1]) for r in runs]
    debug = '[Debug]\n  show_var_residual_norms = true\n[]\n'
    assert decks[1].read_text().replace(debug,'').replace('  nl_abs_tol = 1e-14\n','  nl_abs_tol = 1e-13\n') == decks[0].read_text()
    pipeline_path = E/(args.accurate+'-audits-r1-execution.json')
    pipeline = checked(pipeline_path)
    assert pipeline['passed'] and pipeline['case'] == args.accurate
    paths = [Path(__file__),*receipts,*decks,pipeline_path]
    for stage in pipeline['stages']:
        gate = checked(stage['receipt'])
        marker = 'normal_cone_ledger_passed' if stage['label'] == 'damage-ledger' else 'passed'
        assert gate[marker] and gate['case'] == args.accurate
        paths.append(Path(stage['receipt']))
    mechanical_paths = [E/(case+'-constrained-work-r1.json') for case in [args.baseline,args.accurate]]
    before, after = [checked(path) for path in mechanical_paths]
    assert not before['passed'] and after['passed']
    assert before['relative_work_gate'] == after['relative_work_gate'] == 2e-6
    fields = [Path('build/reference-model')/(case+'.e') for case in [args.baseline,args.accurate]]
    errors = {}
    with Dataset(fields[0]) as a, Dataset(fields[1]) as b:
        assert set(a.variables) == set(b.variables)
        for key in a.variables:
            if key in ['coordx','coordy','time_whole','name_nod_var','name_elem_var','name_glo_var'] or key.startswith('connect'):
                np.testing.assert_array_equal(a[key][:],b[key][:])
            if key.startswith(('vals_nod_var','vals_elem_var')):
                x,y = a[key][:],b[key][:]
                np.testing.assert_array_equal(np.ma.getmaskarray(x),np.ma.getmaskarray(y))
                assert np.isfinite(x.compressed()).all() and np.isfinite(y.compressed()).all()
                errors[key] = float(np.max(abs(np.ma.filled(x-y,0))))
        for i,key in enumerate(chartostring(a['name_glo_var'][:])):
            if key in ['nonlinear_iterations','linear_iterations']:
                continue
            x,y = np.asarray(a['vals_glo_var'][:,i]),np.asarray(b['vals_glo_var'][:,i])
            assert np.isfinite(x).all() and np.isfinite(y).all()
            errors['global/'+key] = float(np.max(abs(x-y)))
    paths += [*mechanical_paths,*fields]
    result = dict(scope=__doc__,passed=True,baseline=args.baseline,accurate=args.accurate,
        baseline_all_physics_accepted=False,accurate_all_original_physics_gates_passed=True,
        baseline_maximum_relative_work_defect=max(r['relative_weak_work_defect'] for r in before['records']),
        accurate_maximum_relative_work_defect=max(r['relative_weak_work_defect'] for r in after['records']),
        unchanged_relative_work_gate=2e-6,absolute_nonlinear_tolerances=[1e-13,1e-14],
        saved_field_absolute_differences=errors,maximum_saved_field_absolute_difference=max(errors.values()),
        saved_field_differences_are_reported_not_an_additional_acceptance_gate=True,
        nonlinear_iterations={case:[int(float(row['nonlinear_iterations'])) for row in run['history']]
            for case,run in zip([args.baseline,args.accurate],runs)},
        propagation_or_physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,result['accurate_maximum_relative_work_defect'],result['maximum_saved_field_absolute_difference'],flush=True)


if __name__ == '__main__':
    main()
