"""Locate MPI field differences by saved state and true damage DOFs.

The original strict comparison remains unchanged. This report distinguishes
output interpolation from Q1 vertex differences; it does not assign a cause
or accept rank equivalence.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from netCDF4 import Dataset
from compare_circular_mpi import fields


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('serial');p.add_argument('parallel');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    paths=[Path('build/reference-model/wilson-landis')/(name+'.e') for name in [a.serial,a.parallel]]
    lhs,rhs=[fields(path) for path in paths]
    assert np.array_equal(lhs[0],rhs[0]) and np.array_equal(lhs[1],rhs[1])
    with Dataset(paths[0]) as f:
        points=np.column_stack([f['coordx'][:],f['coordy'][:]])
        vertices={tuple(x) for x in points[np.unique(np.asarray(f['connect1'][:],int)[:,:4]-1)]}
    vertex=np.array([tuple(x) in vertices for x in lhs[1]])
    records=[]
    for k,time in enumerate(lhs[0]):
        row=dict(time=float(time),fields={})
        for key in sorted(key for key in lhs[3] if key.startswith('nodal/')):
            difference=abs(lhs[3][key][k]-rhs[3][key][k]);index=int(np.argmax(difference))
            row['fields'][key]=dict(maximum_absolute_difference=float(difference[index]),
                reference_position=lhs[1][index].tolist(),Q1_vertex=bool(vertex[index]),
                maximum_vertex_difference=float(np.max(difference[vertex])),
                serial_value=float(lhs[3][key][k,index]),parallel_value=float(rhs[3][key][k,index]))
        records.append(row)
    bindings=[Path(__file__),Path(__file__).with_name('compare_circular_mpi.py'),*paths,*[E/(case+'.json') for case in [a.serial,a.parallel]]]
    out.write_text(json.dumps(dict(scope=__doc__,records=records,rank_equivalence_verified=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in bindings}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
