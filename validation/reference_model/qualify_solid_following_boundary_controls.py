"""Qualify saved boundary controls, retaining identical MPI diagnostic reports."""
from pathlib import Path
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def unique_reports(records, keys, expected, ranks):
    grouped = {}
    for record in records:
        key = tuple(record[k] for k in keys)
        grouped.setdefault(key, []).append(record)
    assert set(grouped) == expected, 'Require every requested action and row.'
    for copies in grouped.values():
        assert 1 <= len(copies) <= ranks
        assert all(copy == copies[0] for copy in copies), 'Rank reports must agree exactly.'
    return [copies[0] for copies in grouped.values()], {str(k): len(v) for k, v in grouped.items()}


def main():
    evidence = Path('validation/evidence/reference-model')
    output = evidence / 'solid-following-fluid-boundary-controls-qualified-r1.json'
    assert not output.exists()
    paths = [Path(__file__), Path(__file__).with_name('verify_solid_following_fluid_boundary.py')]
    records = []
    variables = ['ux', 'uy', 'vwx', 'vwy']
    for ranks, stem in [(1, 'serial'), (2, 'mpi2')]:
        name = 'solid-following-fluid-boundary-' + stem + '-r1'
        for label in ['linear-dt0p1', 'quadratic-dt0p1', 'linear-dt0p05',
                      'quadratic-dt0p05', 'zero-motion', 'wrong-displacement-data', 'boundary-Jacobian']:
            case = name + '-' + label
            receipt = evidence / (case + '.json')
            run = checked(receipt)
            assert run['all_ranks_library_verified']
            assert run['library_sha256'] == '69d1c7fffe336a6ecc2ad586427a25acd06f4d66d9467c7e2adbe04844fc9235'
            runtime = Path('.agent-runtime/reference-model') / case
            log = runtime / (case + '.log')
            paths.extend([receipt, log, runtime / 'control.i'])
            if label != 'boundary-Jacobian':
                assert run['exit_code'] == 0 and len(run['history']) >= 4
                errors = {v: max(float(r[v + '_error']) for r in run['history'][1:]) for v in variables}
                wrong = label == 'wrong-displacement-data'
                passed = (max(errors['ux'], errors['uy']) < 1e-11 and
                          min(errors['vwx'], errors['vwy']) > 1e-3) if wrong else max(errors.values()) < 1e-11
                record = dict(case=case, passed=passed, errors=errors, wrong_data_rejected=wrong)
            else:
                content = log.read_text()
                assert run['exit_code'] != 0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content
                actions = [dict(variable=v, step=float(h), norm=float(n), error=float(e)) for v,h,n,e in re.findall(
                    r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=\S+ error_norm=\S+ relative_error=(\S+)', content)]
                blocks = [dict(column=v, row=r, step=float(h), norm=float(n), error=float(e)) for v,r,h,n,e in re.findall(
                    r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)', content)]
                actions, action_copies = unique_reports(actions, ['variable', 'step'],
                    {(v,h) for v in variables[:2] for h in [1e-6,1e-7]}, ranks)
                blocks, block_copies = unique_reports(blocks, ['column', 'row', 'step'],
                    {(v,r,h) for v in variables[:2] for r in variables for h in [1e-6,1e-7]}, ranks)
                cross = [r for r in blocks if (r['column'], r['row']) in [('ux','vwx'),('uy','vwy')]]
                passed = max(r['error'] for r in actions) < 1e-7 and len(cross) == 4 and min(r['norm'] for r in cross) > .01
                record = dict(case=case, passed=passed, actions=actions, blocks=blocks,
                              identical_action_copies=action_copies, identical_block_copies=block_copies)
            assert passed, record
            records.append(record)
    # Confirm the parser rejects differing copies, missing rows and excess reports.
    sample = dict(variable='ux', step=1e-6, error=0.)
    negative_controls = []
    for label, samples in [('conflicting copies', [sample, dict(sample,error=1.)]),
                           ('missing action', []), ('excess copies', [sample] * 3)]:
        try:
            unique_reports(samples, ['variable','step'], {('ux',1e-6)}, 2)
        except AssertionError:
            negative_controls.append(label)
        else:
            raise AssertionError(label)
    result = dict(passed=True, scope=__doc__, records=records,
        parser_negative_controls_rejected=negative_controls,
        original_mpi_composite_rejection_preserved=True,
        physical_fracture_verified=False, production_adoption=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, '14 saved controls qualified; no new solve')


if __name__ == '__main__':
    main()
