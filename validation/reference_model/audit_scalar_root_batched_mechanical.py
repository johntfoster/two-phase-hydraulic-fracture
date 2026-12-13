"""Retain batched work assembly with the scalar auditor's mineral root.

Use this reader to resolve root-tolerance sensitivity in strongly cancelling
fraction-facet work. The original independent bisection reader is unchanged.
Physical work, trace, root-consistency and boundary gates remain unchanged.
"""
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import os
import types
import numpy as np
import audit_batched_compliant_mechanical as batch
import batched_bracketed_compliant_reference as reference
from model import mineral_volume


def audit(case):
    def root(phi, coefficient, target):
        b, t = np.broadcast_arrays(np.asarray(coefficient, float), np.asarray(target, float))
        return np.array([mineral_volume(phi, bb, tt)
                         for bb, tt in zip(b.ravel(), t.ravel())]).reshape(b.shape)
    energy = types.FunctionType(reference.evaluate.__code__,
        dict(reference.evaluate.__globals__, mineral_volume=root),
        argdefs=reference.evaluate.__defaults__)
    assembly = types.FunctionType(batch.audit.__code__, dict(batch.audit.__globals__, evaluate=energy),
                                 argdefs=batch.audit.__defaults__)
    result = assembly(case)
    paths = [Path(__file__), Path(inspect.getfile(mineral_volume))]
    result['bindings'].update({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    result.update(scope=__doc__, mineral_root_solver='scalar Brent increasing logarithmic branch',
                  batch_geometry_and_work_assembly_unchanged=True,
                  scalar_root_tolerance=5e-15, original_bisection_reader_unchanged=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); os.sched_setaffinity(0, {6})
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result = audit(args.case)
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], result['wall_seconds'], flush=True)
    assert result['passed'], 'Retain raw physical failures; this reader does not waive them.'


if __name__ == '__main__':
    main()
