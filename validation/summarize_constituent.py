#!/usr/bin/env python3
"""Select and bind recorded evidence for the separate-solid manuscript branch.

Does not rerun or replace simulation evidence. With --output, save a new summary.
"""
import argparse
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
paths = {
    'constitutive': 'validation/evidence/full-constitutive-extended-2026-10-26.json',
    'homogeneous': 'validation/evidence/homogeneous-reference.json',
    'compiled': 'validation/moose/compiled-evidence.json',
    'material_bounds': 'validation/moose/material-bounds-evidence.json',
}
data = {k: json.loads((root / p).read_text()) for k, p in paths.items()}
checks = [c for c in data['constitutive']['checks']
          if c['name'].startswith(('I/', 'admissibility/', 'damage/'))]
assert len(checks) == 119 and all(c['passed'] for c in checks)
hom = next(r for r in data['homogeneous']['results'] if r['model'] == 'I')
compiled = data['compiled']
rows = [r for r in compiled['homogeneous'] if r['model'] == 1]
jac = next(r for r in compiled['checks'] if r['name'] == 'jacobian_model1')
material = [r for r in data['material_bounds'] if r['model'] == 1]
# Bind both raw results and exact numerical sources, without changing historical records.
raw = {}
for run in compiled['runs'] + [r['run'] for r in material]:
    if run['tag'] not in {'hom1n20','hom1n40','hom1n80','mms1n4','mms1n8',
                          'mms1n16','jacobian1','material1','unloading1'}:
        continue
    for kind in ('log', 'csv'):
        p = root / 'validation/moose' / run['raw_' + kind]
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        assert h == run[kind + '_sha256'], str(p)
        raw[str(p.relative_to(root))] = h
source_hashes = data['constitutive']['source_sha256']
for p, h in source_hashes.items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == h, p
result = {
    'scope': 'Separate A/B fracture energies; one shared damage field; existing model I / model=1',
    'evidence_kind': 'Selection of unchanged recorded evidence, not a new simulation',
    'input_sha256': {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in paths.values()},
    'numerical_source_sha256': source_hashes,
    'raw_sha256': raw,
    'constitutive': {'applicable': len(checks), 'constituent_specific': 82, 'shared': 37,
                     'passed': sum(c['passed'] for c in checks),
                     'maximum_scaled_error': max(c['scaled_error'] for c in checks)},
    'homogeneous': hom,
    'compiled': {'jacobian': jac, 'homogeneous': rows,
                 'max_independent_BE_defect': max(r['independent_BE_max_defect'] for r in rows),
                 'max_endpoint_mass_defect': max(r['total_mass_defect'] for r in rows),
                 'manufactured': [r for r in compiled['manufactured'] if r['model'] == 1],
                 'material_bounds': material},
}
p = argparse.ArgumentParser()
p.add_argument('--output', type=Path)
a = p.parse_args()
out = json.dumps(result, indent=2) + '\n'
if a.output:
    a.output.write_text(out)
else:
    print(out, end='')
