"""Audit both-phase artificial work with independent scalar mineral roots.

Retain physical work, chemical tests, temporal and projection remainders.
Add water's opposite saturation gradient with its own density in every
artificial volume, consistency, penalty and adjoint term.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import types
import audit_cached_compliant_fluid_work as cached
import audit_cached_scalar_root_fluid_work as scalar


def load_assembly(name):
    assert name == 'verify_intrinsic_fluid_energy_ledger'
    path = Path(__file__).with_name('_both_phase_fluid_work_assembly.py')
    manifest = Path('validation/evidence/reference-model/both-phase-entropy-fixed-state-forms-r1.json')
    control = json.loads(manifest.read_text()); assert control['passed']
    for source, digest in control['bindings'].items():
        assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location('both_phase_fluid_work_assembly', path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module, manifest


def audit(case, mechanical, name, domain_gate=None):
    paired = types.FunctionType(cached.audit.__code__,
        dict(cached.audit.__globals__, load=load_assembly), argdefs=cached.audit.__defaults__)
    reference = types.FunctionType(scalar.audit.__code__,
        dict(scalar.audit.__globals__, cached=types.SimpleNamespace(audit=paired)),
        argdefs=scalar.audit.__defaults__)
    result = reference(case, mechanical, name, domain_gate)
    result.update(scope=__doc__, both_phase_entropy=True,
                  work_and_energy_remainder_assembly_unchanged=False,
                  scalar_volume_facet_and_remainder_assembly_unchanged=False,
                  physical_work_and_temporal_remainders_unchanged=True,
                  artificial_phase_work_is_not_physical_heating=True)
    result['bindings'][str(Path(__file__))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mechanical', required=True)
    parser.add_argument('--name', required=True); parser.add_argument('--domain-gate')
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result = audit(args.case, args.mechanical, args.name, args.domain_gate)
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed paired phase-work evidence.'


if __name__ == '__main__':
    main()
