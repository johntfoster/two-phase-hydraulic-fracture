"""Check identical mechanical preparations with unused gradients enabled/off.

Require identical physical inputs, the same application library, independent
equilibrium and KKT audits, and every saved physical field. No flow or opening
resolution follows from this preparation control.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import numpy as np
from netCDF4 import Dataset, chartostring


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    record = json.loads(Path(path).read_text())
    for item, digest in record.get('bindings', {}).items():
        assert sha(item) == digest, item
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--default', required=True)
    parser.add_argument('--disabled', required=True)
    parser.add_argument('--default-equilibrium', required=True)
    parser.add_argument('--disabled-equilibrium', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    paths, runs, decks, fields = [Path(__file__)], [], [], []
    for case, equilibrium in [(args.default, args.default_equilibrium), (args.disabled, args.disabled_equilibrium)]:
        receipt, audit_path = [evidence/(name+'.json') for name in [case, equilibrium]]
        run, audit = checked(receipt), checked(audit_path)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert run['parameters']['stage'] == 'mechanical_preparation'
        assert audit['passed'] and audit['case'] == case
        assert run['parameters']['grain_compliance_choice'] == 'physical'
        deck = Path(run['command'][run['command'].index('-i')+1])
        assert sha(deck) == run['input_sha256']
        field = Path('build/reference-model')/(case+'.e')
        assert sha(field) == run['bindings'][str(field)]
        paths += [receipt, audit_path, deck, field]
        runs.append(run)
        decks.append(deck.read_text())
        fields.append(field)
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    for key in ['material', 'gas', 'quadrature_order', 'beta_s', 'grain_compliance_choice']:
        assert runs[0]['parameters'][key] == runs[1]['parameters'][key], key
    marker = '    compute_fraction_gradients = false\n'
    assert marker not in decks[0] and decks[1].count(marker) == 1
    assert decks[0] == decks[1].replace(marker, '')
    errors = {}
    with Dataset(fields[0]) as a, Dataset(fields[1]) as b:
        assert set(a.variables) == set(b.variables)
        for key in a.variables:
            if key in ['time_whole', 'coordx', 'coordy', 'name_nod_var', 'name_elem_var', 'name_glo_var'] or key.startswith('connect'):
                np.testing.assert_array_equal(a[key][:], b[key][:])
            if re.match(r'vals_(nod|elem)_var', key):
                x, y = a[key][:], b[key][:]
                np.testing.assert_array_equal(np.ma.getmaskarray(x), np.ma.getmaskarray(y))
                assert np.isfinite(x.compressed()).all() and np.isfinite(y.compressed()).all()
                errors[key] = float(np.max(abs(np.ma.filled(x-y, 0))))
        names = list(chartostring(a['name_glo_var'][:]))
        for i, name in enumerate(names):
            if name in ['nonlinear_iterations', 'linear_iterations']:
                continue
            x, y = np.asarray(a['vals_glo_var'][:, i]), np.asarray(b['vals_glo_var'][:, i])
            assert np.isfinite(x).all() and np.isfinite(y).all()
            errors['global/'+name] = float(np.max(abs(x-y)))
    maximum = max(errors.values())
    gate = 5e-11
    passed = maximum < gate
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, default=args.default,
        disabled=args.disabled, errors=errors, maximum_absolute_physical_field_difference=maximum,
        absolute_field_gate=gate, physical_input_identity_except_unused_calculation_verified=True,
        same_library_sha256=runs[0]['library_sha256'], both_independent_equilibrium_audits_passed=True,
        flow_or_physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths}), indent=2)+'\n')
    print(output, maximum, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
