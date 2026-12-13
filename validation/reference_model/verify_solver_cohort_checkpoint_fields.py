"""Verify rebuilt direct fields allowing only native-checkpoint output differences.

Require exact equality of all frozen physical sources and only the declared
preconditioner addition. Different library hashes are recorded explicitly.
The same saved-field gate as the native controls remains 5e-11; solver
counters are reported separately. No refined-flow acceptance follows.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
from netCDF4 import Dataset, chartostring


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference')
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--cohort-manifest', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    manifest_path = Path(args.cohort_manifest)
    manifest = json.loads(manifest_path.read_text())
    old_root = Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app')
    new_root = manifest_path.parent/'moose_app'
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    expected = set()
    for name, digest in manifest['frozen_source_sha256'].items():
        old = Path(name)
        new = new_root/old.relative_to(old_root)
        assert sha(old) == sha(new) == digest, name
        expected.add(new)
    for name, digest in manifest['added_files'].items():
        path = Path(name)
        assert sha(path) == digest, name
        expected.add(path)
    actual = {p for folder in ['include', 'src'] for p in (new_root/folder).rglob('*')
              if p.suffix in ['.C', '.h'] and p.is_file()}
    assert actual == expected
    receipts = [evidence/(name+'.json') for name in [args.reference, args.case]]
    runs = [json.loads(path.read_text()) for path in receipts]
    for run in runs:
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        for name, digest in run['bindings'].items():
            assert sha(name) == digest, name
        params = run['parameters']
        assert params['grain_compliance_choice'] == 'physical'
        assert params['beta_s'] == 1/params['material']['K_s']
    assert runs[0]['library_sha256'] == manifest['frozen_library_sha256']
    assert Path(runs[1]['parameters']['app']).resolve().parent == new_root.resolve()
    assert runs[1]['library_sha256'] == sha(new_root/'lib/libfour_phase_fracture-opt.so.0')
    for key in ['material', 'gas', 'rate', 'dt', 'source_start_time', 'well_half_width',
                'quadrature_order', 'condense_solid_velocity', 'pressure_jump_evaluation']:
        assert runs[0]['parameters'][key] == runs[1]['parameters'][key], key
    decks = [Path('.agent-runtime/reference-model')/name/'flow.i'
             for name in [args.reference, args.case]]
    normalized = []
    for deck, run in zip(decks, runs):
        text = deck.read_text()
        assert '[Preconditioning]' not in text, 'This control requires the default direct solver.'
        prepared = run['parameters']['prepared_from'] or run['parameters']['name']+'-prepare'
        field = (Path('build/reference-model')/(prepared+'.e')).resolve()
        assert str(field) in text
        text = text.replace(str(field), 'QUALIFIED_PREPARATION_FIELD')
        assert text.count('[Outputs]\n') == 1
        text = text.replace('[Outputs]\n  checkpoint = true\n', '[Outputs]\n')
        normalized.append(re.sub(r'^  petsc_options(?:_iname|_value)? = .*\n', '', text, flags=re.M))
    assert normalized[0] == normalized[1], 'Unexpected physical input difference.'
    fields = [Path('build/reference-model')/(name+'.e')
              for name in [args.reference, args.case]]
    errors, counters = {}, {}
    with Dataset(fields[0]) as old, Dataset(fields[1]) as new:
        for key in ['connect1', 'coordx', 'coordy', 'name_nod_var', 'name_elem_var', 'name_glo_var']:
            np.testing.assert_array_equal(old[key][:], new[key][:])
        np.testing.assert_allclose(old['time_whole'][:], new['time_whole'][:], rtol=0, atol=1e-12)
        for key in new.variables:
            if not key.startswith(('vals_nod_var', 'vals_elem_var', 'vals_glo_var')):
                continue
            u, v = old[key][:], new[key][:]
            for value in [u, v]:
                assert not np.any(np.ma.getmaskarray(value)) and np.all(np.isfinite(value)), key
            if key == 'vals_glo_var':
                for j, name in enumerate(chartostring(new['name_glo_var'][:])):
                    if name in ['linear_iterations', 'nonlinear_iterations']:
                        counters[str(name)] = dict(reference=np.asarray(u)[:, j].tolist(),
                                                   current=np.asarray(v)[:, j].tolist())
                    else:
                        errors['global_'+str(name)] = float(np.max(abs(u[:, j]-v[:, j])))
            else:
                errors[key] = float(np.max(abs(u-v)))
    maximum = max(errors.values())
    passed = maximum < 5e-11
    paths = [Path(__file__), manifest_path, *receipts, *decks, *fields]
    output.write_text(json.dumps(dict(scope=__doc__, reference=args.reference, case=args.case,
        passed=passed, physical_sources_byte_identical=True, native_checkpoint_output_difference_allowed=True,
        source_library_sha256=runs[0]['library_sha256'],
        rebuilt_library_sha256=runs[1]['library_sha256'],
        maximum_absolute_field_difference=maximum, field_errors=errors,
        solver_counters=counters, absolute_gate=5e-11,
        reduced_field_split_and_refined_flow_qualified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(output, passed, maximum, flush=True)
    assert passed


if __name__ == '__main__':
    main()
