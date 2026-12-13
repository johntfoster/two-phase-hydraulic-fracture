"""Sample the uniform full-damage premise in completed physical histories.

Report final-state Q1 damage at the same4x4 Gauss volume points used by SEVENTH
quadrature. This is neither a force audit nor a nonlinear-failure diagnosis.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',nargs='+',required=True)
    parser.add_argument('--name',required=True);args=parser.parse_args()
    out=Path('validation/evidence/reference-model')/(args.name+'.json');assert not out.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    bindings={str(Path(__file__)):sha(__file__)};rows=[]
    for case in args.case:
        p=Path('build/reference-model')/(case+'.e')
        r=Path('validation/evidence/reference-model')/(case+'.json')
        d=json.loads(r.read_text());assert d['exit_code']==0 and d['all_ranks_library_verified']
        assert d['parameters']['quadrature_order']=='SEVENTH'
        digest=sha(p);assert digest==d['bindings'][str(p)]
        with Dataset(p) as f:
            assert f['connect1'].elem_type=='QUAD9'
            names=list(chartostring(f['name_nod_var'][:]))
            nodal=np.asarray(f['vals_nod_var'+str(names.index('d')+1)][-1])
            conn=np.asarray(f['connect1'][:],int)-1;time=float(f['time_whole'][-1])
        values=[]
        for x in np.polynomial.legendre.leggauss(4)[0]:
            for y in np.polynomial.legendre.leggauss(4)[0]:
                P=np.array([(1-x)*(1-y),(1+x)*(1-y),(1+x)*(1+y),(1-x)*(1+y)])/4
                values.append(nodal[conn[:,:4]]@P)
        v=np.stack(values);eps=32*np.finfo(float).eps
        rows.append(dict(case=case,time=time,maximum_volume_quadrature_damage=float(v.max()),
            samples=int(v.size),exact_fully_damaged_samples=int(np.sum(v==1)),
            samples_with_damage_above_1_minus_1e6=int(np.sum(v>1-1e-6)),
            passed=bool(np.all(np.isfinite(v)) and v.min()>=-eps and v.max()<=1+eps)))
        bindings[str(p)]=digest;bindings[str(r)]=sha(r)
    result=dict(scope=__doc__,passed=all(r['passed'] for r in rows),records=rows,
                polynomial_positivity_or_full_damage_region_certificate=False,bindings=bindings)
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'])
    assert result['passed']


if __name__=='__main__':main()
