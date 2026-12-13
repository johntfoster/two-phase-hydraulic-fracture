"""Retain the full1e-8 homogeneity gate with matched Newton corrections."""
from pathlib import Path
import argparse
import json
import hashlib
import numpy as np
from verify_orientation_load_scaling import data


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',default='orientation-iteration-control-homogeneity-r2')
    parser.add_argument('--scaled-case',default='orientation-normalized-k20-scaled-control-r2');args=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(args.name+'.json');assert not out.exists()
    names=['orientation-normalized-k20-unit-control-r2',args.scaled_case]
    runs=[json.loads((E/(n+'.json')).read_text()) for n in names]
    assert all(r['exit_code']==0 and r['parameters']['minimum_nonlinear_iterations']==2 for r in runs)
    A,B=[data(n) for n in names];N,M,G,C,path=A;n,m,g,c,path2=B;assert np.array_equal(C,c)
    gradient=abs(runs[1]['parameters']['nominal_pressure_gradient']);assert 0<gradient<1
    errors={k:float(np.max(abs(n[k]/gradient-N[k]))/max(1.,np.max(abs(N[k])))) for k in ['qx','qy','pw']}
    errors['pressure_cell']=float(np.max(abs(m['pressure_cell']/gradient-M['pressure_cell']))/max(1.,np.max(abs(M['pressure_cell']))))
    errors['heating']=float(abs(g['dissipation']/(gradient**2*G['dissipation'])-1))
    assert max(errors.values())<1e-8,errors
    bindings={str(p):sha(p) for p in [path,path2,*(E/(n+'.json') for n in names),Path(__file__)]}
    for name in names:
        for suffix in ['-batched-mass-work','-geometry']:
            p=E/(name+suffix+'.json');r=json.loads(p.read_text());bindings[str(p)]=sha(p)
            if suffix=='-batched-mass-work':
                assert r['maximum_cell_mass_rate_defect']<3e-11 and r['relative_energy_balance_defect']<1e-5
            else:
                v=r['cases'][0];assert abs(v['volume_equivalent_band_opening']-v['nominal_far_opening'])<1e-11
        p=Path('.agent-runtime')/(name+'-actual-loader.json');r=json.loads(p.read_text());assert len(r)==1
        assert all(v==runs[0]['library_sha256'] for d in r.values() for v in d['libraries'].values());bindings[str(p)]=sha(p)
    out.write_text(json.dumps(dict(scope='Matched minimum-iteration unit/scaled solve, same full pressure/flux/heating homogeneity tolerance and unchanged mass/work/geometry gates. Earlier default-stopping pressure mismatch remains preserved.',
        cases=names,relative_errors=errors,bindings=bindings,library_sha256=runs[0]['library_sha256']),indent=2)+'\n')
    print(out,errors,flush=True)


if __name__=='__main__':main()
