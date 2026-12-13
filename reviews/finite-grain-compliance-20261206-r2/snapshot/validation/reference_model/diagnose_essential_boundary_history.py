"""Locate raw essential-boundary drift without changing a work-audit verdict.

This diagnostic uses the rectangular fixture's prescribed zero displacement
and unit starter damage. It reports stored degrees of freedom, not residual
forces or a bound on boundary work. A small increment alone is not acceptance.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from verify_prepared_intrinsic_transfer import read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    receipt = evidence/(args.case+'.json')
    run = json.loads(receipt.read_text())
    assert run['exit_code'] == 0
    field = Path('build/reference-model')/(args.case+'.e')
    data = read(field)
    points = data['points']
    assert np.allclose(points.min(axis=0), 0.)
    assert np.allclose(points.max(axis=0), 6.)
    boundary = np.flatnonzero(np.any((abs(points)<1e-12) | (abs(points-6)<1e-12), axis=1))
    vertices = np.unique(data['conn'][:, :4])
    seed = vertices[(abs(points[vertices, 1]-3)<1e-8) &
                    (points[vertices, 0]>=2-1e-12) & (points[vertices, 0]<=4+1e-12)]
    records = []
    for variable, nodes, prescribed in [('ux', boundary, 0.), ('uy', boundary, 0.), ('d', seed, 1.)]:
        values = data['nod'][variable][:, nodes]
        increments = np.diff(values, axis=0)
        index = np.unravel_index(np.argmax(abs(increments)), increments.shape)
        step, local_node = index
        records.append(dict(variable=variable, prescribed_value=prescribed,
            maximum_absolute_value_error=float(np.max(abs(values-prescribed))),
            maximum_absolute_increment=float(abs(increments[index])),
            exactly_prescribed=bool(np.all(values==prescribed)),
            witness=dict(node_id=int(nodes[local_node])+1,
                reference_position=points[nodes[local_node]].tolist(),
                times=data['times'][step:step+2].tolist(),
                values=values[step:step+2, local_node].tolist())))
    paths = [Path(__file__), Path(__file__).with_name('verify_prepared_intrinsic_transfer.py'), receipt, field]
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, records=records,
        changes_existing_work_verdict=False, boundary_work_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output)
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
