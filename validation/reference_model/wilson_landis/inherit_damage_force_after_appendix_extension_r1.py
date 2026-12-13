"""Carry unchanged held-field results across a verified append-only manuscript edit."""
from pathlib import Path
import copy
import json
from verify_kgd_bracket_prefix import sha

E = Path('validation/evidence/reference-model')
original_path = E/'KGD-held-field-damage-force-limit-r1.json'
original = json.loads(original_path.read_text())
current = Path('sections/reference_equations.tex')
frozen = Path('.archive/intrinsic-damage-layer-paper-predecessor-20261211-r1')/current
assert current.read_bytes() == frozen.read_bytes() + b'\\input{sections/prescribed_damage_flow_checks}\n'
for path, digest in original['bindings'].items():
    assert sha(frozen if path == str(current) else path) == digest, path
output = E/'KGD-held-field-damage-force-limit-appendix-inheritance-r1.json'
assert not output.exists()
result = copy.deepcopy(original)
result.update(scope=__doc__, original_scientific_scope=original['scope'],
    provenance_inheritance_verified=True, numerical_diagnostic_rerun=False,
    append_only_source_extension_verified=True, all_numerical_records_unchanged=True,
    inherited_from=str(original_path), source_substitution={str(current):str(frozen)})
result['bindings'] = {str(path):sha(path) for path in [
    *map(Path, original['bindings']), frozen, original_path, Path(__file__)]}
assert result['records'] == original['records']
output.write_text(json.dumps(result,indent=2)+'\n')
print(output)
