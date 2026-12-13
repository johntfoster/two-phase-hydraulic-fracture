"""Compare imported fields and compiled nodal forces with the saved ledger."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import numpy as np
from verify_prepared_intrinsic_transfer import read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('probe'); parser.add_argument('--nodal-ledger', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    probe_path = E/(args.probe+'.json'); probe = json.loads(probe_path.read_text())
    ledger_path = E/(args.nodal_ledger+'.json'); ledger = json.loads(ledger_path.read_text())
    assert probe['diagnostic_export_completed'] and probe['case'] == ledger['case']
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [probe, ledger]:
        for p, h in result['bindings'].items(): assert sha(p) == h, p
    field = Path('build/reference-model')/(probe['case']+'.e')
    original = read(field); imported_path = Path(probe['imported_fields']); imported = read(imported_path)
    def key(point): return tuple(np.round(point[:2], 12))
    index = {key(p):i for i, p in enumerate(original['points'])}
    assert len(index) == len(original['points'])
    permutation = np.array([index[key(p)] for p in imported['points']])
    assert len(set(permutation)) == len(index)
    k = probe['saved_state_index']
    errors = {name:float(np.max(abs(imported['nod'][name][0]-original['nod'][name][k, permutation])))
              for name in ['ux', 'uy', 'd', 'pw', 'sg']}
    errors['old_damage'] = float(np.max(abs(imported['nod']['old_damage'][0]-original['nod']['d'][k-1, permutation])))
    def centers(record): return record['points'][record['conn']].mean(axis=1)
    source_cells = {key(p):i for i, p in enumerate(centers(original))}
    cell_permutation = np.array([source_cells[key(p)] for p in centers(imported)])
    assert len(set(cell_permutation)) == len(source_cells)
    errors['pressure_cell'] = float(np.max(abs(imported['cell']['pressure_cell'][0]
        -original['cell']['pressure_cell'][k, cell_permutation])))
    vectors_path = Path(ledger['nodal_ledger_vectors'])
    vectors = np.load(vectors_path)
    steps = np.flatnonzero(vectors['saved_state_indices'] == k); assert len(steps) == 1
    step = int(steps[0]); slots = {int(node):i for i, node in enumerate(vectors['node_ids'])}
    exported_path = Path(probe['nodal_residual_export'])
    exported = list(csv.DictReader(exported_path.open()))
    assert len(exported) == len(slots)
    rows = []; seen = set()
    for row in exported:
        point = [float(row[name]) for name in ['x', 'y']]
        node = index[key(point)]; assert node in slots and node not in seen; seen.add(node)
        slot = slots[node]
        expected = float(vectors['residual'][step, slot]); actual = float(row['residual'])
        rows.append(dict(source_node_index=node, coordinates=point,
            imported_primary_damage=float(row['solution']), source_damage=float(original['nod']['d'][k, node]),
            compiled_residual=actual, independent_residual=expected,
            difference=actual-expected, prescribed=bool(vectors['prescribed'][step, slot])))
    maximum = max(abs(r['difference']) for r in rows if not r['prescribed'])
    field_error = max(errors.values())
    passed = field_error < 5e-11 and maximum < 1e-15
    paths = [Path(__file__), probe_path, ledger_path, field, imported_path, vectors_path, exported_path]
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, case=probe['case'], saved_state_index=k,
        field_import_errors=errors, maximum_field_import_error=field_error, field_gate=5e-11,
        maximum_nonprescribed_compiled_independent_residual_difference=maximum,
        absolute_residual_comparison_gate=1e-15, records=rows,
        source_snapshot_restart_qualified=False, physical_work_or_propagation_acceptance_established=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, passed, field_error, maximum, flush=True)
    assert passed, 'Preserve failed field import or compiled residual comparison.'


if __name__ == '__main__':
    main()
