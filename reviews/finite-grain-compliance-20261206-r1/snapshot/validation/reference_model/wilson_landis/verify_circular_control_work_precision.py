"""Original circular weak-work identity with qualified precise water volumes.

Use the source-bound native-control reader and the extended mass arithmetic
qualified by the required mass receipt. Preserve the original work identity,
boundary terms, finite-material derivative, time remainders and 2e-6 gate.
The endpoint deformation derivative retains its original arithmetic.
"""
from pathlib import Path
import argparse
import hashlib
import json

from verify_circular_control_mass_precision import ExtendedFields
from audit_circular_native_control import ControlFields
import verify_circular_kgd_work as original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mass', required=True)
    parser.add_argument('--damage-gate', required=True); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    out = E/(args.name+'.json'); assert not out.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    mass = E/(args.mass+'.json'); damage = E/(args.damage_gate+'.json')
    for path in [mass, damage]:
        record = json.loads(path.read_text())
        assert record['passed'] and record['case'] == args.case
        for source, digest in record['bindings'].items():
            assert sha(source) == digest, source
    record = json.loads(mass.read_text())
    assert record['original_mass_audit_bytecode_unchanged']
    assert record['scalar_precision_qualification']['passed']
    old = original.Fields; original.Fields = ExtendedFields
    try:
        result = original.audit(args.case, args.mass)
    finally:
        original.Fields = old
    result.update(scope=__doc__, underlying_audit_scope=original.__doc__,
        metadata_and_inherited_field_qualification=ControlFields.qualifications,
        independent_common_damage_gate=str(damage),
        endpoint_deformation_derivative_arithmetic_unchanged=True,
        full_figure_agreement_or_propagation_resolution_established=False)
    paths = [Path(__file__), Path(original.__file__), mass, damage,
        Path(__file__).with_name('verify_circular_control_mass_precision.py'), *ControlFields.dependencies]
    result['bindings'].update({str(p): sha(p) for p in paths})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], max(r['relative_weak_work_defect'] for r in result['records']), flush=True)
    assert result['passed'], 'Preserve failed work evidence; do not relax gates.'


if __name__ == '__main__':
    main()
