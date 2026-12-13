"""Audit a completed matched loading history with qualified precise volumes.

Use the existing 70-digit-qualified mineral-volume arithmetic and unchanged
mass/work audit bytecode. Read direct run metadata rather than adapting a
native-control receipt. Require the independent common damage gate and exact
source/output bindings. No application or acceptance tolerance changes.
"""
from pathlib import Path
import argparse
import hashlib
import json
import types

from circular_kgd_fields import Fields
from verify_circular_control_mass_precision import ExtendedFields, PrecisionArrays, qualify
import verify_circular_kgd_mass as mass_audit
import verify_circular_kgd_work as work_audit


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class DirectExtendedFields(ExtendedFields):
    def __init__(self, case):
        path = Path('validation/evidence/reference-model')/(case+'.json')
        run = json.loads(path.read_text())
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        p = run['parameters']
        assert p['beta_s'] == 0 and p['stage'] == 'coupled_loading'
        assert p['grain_compliance_choice'] == 'explicit_zero'
        for source, digest in run['bindings'].items():
            assert sha(source) == digest, source
        Fields.__init__(self, case)
        assert abs(self.times[-1]-p['end']) < 1e-10
        assert sha(self.exodus) == run['bindings'][str(self.exodus)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--damage-gate', required=True)
    parser.add_argument('--mode', choices=['mass', 'work'], required=True)
    parser.add_argument('--mass'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    out = E/(args.name+'.json'); assert not out.exists()
    gate = E/(args.damage_gate+'.json'); check = json.loads(gate.read_text())
    assert check['passed'] and check['case'] == args.case
    assert 0 < check['gates']['common_scaled_inactive_damage_l2'] <= 1e-12
    dependencies = [gate]
    if args.mode == 'work':
        assert args.mass
        mass = E/(args.mass+'.json'); check_mass = json.loads(mass.read_text())
        assert check_mass['passed'] and check_mass['case'] == args.case
        assert check_mass['scalar_precision_qualification']['passed']
        assert check_mass['original_mass_audit_bytecode_unchanged']
        dependencies.append(mass)
    for path in dependencies:
        for source, digest in json.loads(path.read_text())['bindings'].items():
            assert sha(source) == digest, source
    fields = DirectExtendedFields(args.case)
    qualification = qualify(fields.data)
    if args.mode == 'mass':
        context = dict(mass_audit.audit.__globals__, Fields=DirectExtendedFields, np=PrecisionArrays())
        audit = types.FunctionType(mass_audit.audit.__code__, context)
        assert audit.__code__.co_code == mass_audit.audit.__code__.co_code
        result = audit(args.case)
    else:
        context = dict(work_audit.audit.__globals__, Fields=DirectExtendedFields)
        audit = types.FunctionType(work_audit.audit.__code__, context)
        assert audit.__code__.co_code == work_audit.audit.__code__.co_code
        result = audit(args.case, args.mass)
    result.update(scope=__doc__, scalar_precision_qualification=qualification,
                  original_mass_audit_bytecode_unchanged=True,
                  audit_bytecode_unchanged=True, direct_completed_metadata=True,
                  maximum_extended_mineral_root_residual=DirectExtendedFields.maximum_root_residual,
                  full_figure_agreement_established=False)
    files = [Path(__file__), Path(mass_audit.__file__), Path(work_audit.__file__),
             Path(__file__).with_name('verify_circular_control_mass_precision.py'),
             Path(__file__).with_name('circular_kgd_fields.py'), *dependencies]
    result['bindings'].update({str(p): sha(p) for p in files})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed evidence without relaxing gates.'


if __name__ == '__main__':
    main()
