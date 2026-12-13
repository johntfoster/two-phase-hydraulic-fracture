"""Use cached fluid states with the scalar reference's mineral-root solver."""
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import os
import types
import numpy as np
import audit_cached_compliant_fluid_work as cached
import batched_fluid_work_states as states
import batched_bracketed_compliant_reference as reference
from model import mineral_volume


def audit(case, mechanical, name, domain_gate=None):
    def root(phi, coefficient, target):
        b, t = np.broadcast_arrays(np.asarray(coefficient, float), np.asarray(target, float))
        return np.array([mineral_volume(phi, bb, tt) for bb, tt in zip(b.ravel(), t.ravel())]).reshape(b.shape)
    energy = types.FunctionType(reference.evaluate.__code__,
        dict(reference.evaluate.__globals__, mineral_volume=root),
        argdefs=reference.evaluate.__defaults__)
    factory = types.FunctionType(states.factory.__code__, dict(states.factory.__globals__, evaluate=energy))
    assembler = types.FunctionType(cached.audit.__code__, dict(cached.audit.__globals__, factory=factory),
                                   argdefs=cached.audit.__defaults__)
    result = assembler(case, mechanical, name, domain_gate)
    paths = [Path(__file__), Path(inspect.getfile(mineral_volume))]
    result['bindings'].update({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    result.update(scope=__doc__, mineral_root_solver='scalar Brent increasing logarithmic branch',
                  scalar_root_tolerance=5e-15, work_and_energy_remainder_assembly_unchanged=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mechanical', required=True)
    parser.add_argument('--name', required=True); parser.add_argument('--domain-gate')
    args = parser.parse_args(); os.sched_setaffinity(0, {6})
    output = Path('validation/evidence/reference-model')/(args.name+'.json'); assert not output.exists()
    result = audit(args.case, args.mechanical, args.name, args.domain_gate)
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed phase-work checks.'


if __name__ == '__main__':
    main()
