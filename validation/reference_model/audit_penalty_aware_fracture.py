"""Reconstruct fracture phase masses or fluid work with the bound entropy penalty.

Use the qualified paired readers, replacing only their entropy face
coefficient. Preserve the pressure coefficient, reference states, volume
and consistency terms, adjoint terms and all acceptance tolerances.
"""
import argparse
import hashlib
import inspect
import json
import os
from pathlib import Path
import types

from fracture_entropy_penalty_input import inspect as inspect_penalties


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def coefficient(case):
    receipt = Path('validation/evidence/reference-model')/(case+'.json')
    run = json.loads(receipt.read_text())
    deck = Path('.agent-runtime/reference-model')/case/'flow.i'
    assert run['bindings'][str(deck)] == sha(deck), 'Read only the solved, hash-bound input.'
    assert run['parameters']['gas'], 'This reader requires the paired two-fluid formulation.'
    return inspect_penalties(deck.read_text()), receipt, deck


def transformed_function(function, old, new, namespace, generated):
    source = inspect.getsource(function)
    assert source.count(old) == 1, 'Stop if the qualified source assembly changes.'
    transformed = source.replace(old, new)
    with generated.open('x') as stream:
        stream.write(transformed)
    exec(compile(transformed, str(generated), 'exec'), namespace)
    return namespace[function.__name__]


def audit(case, name, kind, mechanical=None, domain_gate=None):
    wiring, receipt, deck = coefficient(case)
    penalty = wiring['entropy_penalty']
    generated = Path('.agent-runtime')/(name+'-penalty-reader.py')
    if kind == 'mass':
        import audit_both_phase_compliant_mass as base
        function = transformed_function(base.audit,
            '+4/face_h*.5*(ca+cb)*', '+entropy_face_penalty/face_h*.5*(ca+cb)*',
            dict(base.audit.__globals__, entropy_face_penalty=penalty), generated)
        result = function(case)
    else:
        assert kind == 'fluid-work' and mechanical
        import audit_both_phase_fluid_work as base
        module, manifest = base.load_assembly('verify_intrinsic_fluid_energy_ledger')
        clone = types.ModuleType('penalty_aware_fracture_assembly')
        clone.__dict__.update(vars(module))
        transformed_function(module.audit,
            '+4/h*.5*(A+C)*dS)', '+entropy_face_penalty/h*.5*(A+C)*dS)',
            clone.__dict__, generated)
        clone.entropy_face_penalty = penalty
        def load(name):
            assert name == 'verify_intrinsic_fluid_energy_ledger'
            return clone, manifest
        function = types.FunctionType(base.audit.__code__,
            dict(base.audit.__globals__, load_assembly=load), argdefs=base.audit.__defaults__)
        result = function(case, mechanical, name, domain_gate)
        result['bindings'][str(Path(base.__file__))] = sha(base.__file__)
    result.update(scope=__doc__, entropy_face_penalty=penalty, pressure_face_penalty=4,
                  penalty_wiring=wiring, penalty_reader_kind=kind,
                  source_acceptance_tolerances_unchanged=True)
    for path in (Path(__file__), generated, receipt, deck,
                 Path(__file__).with_name('fracture_entropy_penalty_input.py')):
        result['bindings'][str(path)] = sha(path)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--kind', required=True, choices=('mass', 'fluid-work'))
    parser.add_argument('--mechanical')
    parser.add_argument('--domain-gate')
    args = parser.parse_args()
    os.sched_setaffinity(0, {6})
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result = audit(args.case, args.name, args.kind, args.mechanical, args.domain_gate)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed input-aware mass/work evidence.'


if __name__ == '__main__':
    main()
