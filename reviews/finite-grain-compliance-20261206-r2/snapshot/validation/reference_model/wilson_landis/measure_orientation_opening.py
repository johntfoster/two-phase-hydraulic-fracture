"""Volume-equivalent opening of a prescribed or relaxed fully damaged band."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
from netCDF4 import Dataset,chartostring
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_fracture_transport import shapes


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(name):
    rp=Path('validation/evidence/reference-model')/(name+'.json');run=json.loads(rp.read_text());assert run['exit_code']==0
    path=Path('build/reference-model/wilson-landis/orientation')/(name+'.e')
    with Dataset(path) as f:
        names=list(chartostring(f['name_nod_var'][:]))
        xy=np.array([f['coordx'][:],f['coordy'][:]]).T;conn=np.asarray(f['connect1'][:])-1
        key='ux' if 'ux' in names else 'zero'
        nod={key:np.asarray(f[f'vals_nod_var{names.index(key)+1}'][-1]) for key in (key,'uy','d')}
    u=np.stack([nod[key],nod['uy']],axis=-1)[conn];damage=nod['d'][conn[:,:4]]
    nodes,weights=np.polynomial.legendre.leggauss(3);total=band=reference_band=0.;minimum=1e100
    for e,cell in enumerate(conn):
        for x,wx in zip(nodes,weights):
            for y,wy in zip(nodes,weights):
                N,G,L,B=shapes(x,y,2.);reference=xy[cell].T@G;weight=wx*wy*np.linalg.det(reference)
                F=np.eye(3);F[:2,:2]+=u[e].T@(G@np.linalg.inv(reference));J=np.linalg.det(F);minimum=min(minimum,float(J))
                total+=weight*(J-1)
                if L@damage[e]>=1-1e-12:band+=weight*(J-1);reference_band+=weight
    p=run['parameters'];nominal=p['opening'];length=p['length'];assert abs(total/length-nominal)<1e-11,(name,total/length,nominal)
    if key=='zero':assert abs(band/length-nominal)<1e-11,(name,band/length,nominal)
    return dict(case=name,nominal_far_opening=nominal,total_current_volume_change_per_period=total,
        volume_equivalent_band_opening=band/length,band_to_far_opening_ratio=band/(length*nominal),
        fully_damaged_reference_area=reference_band,minimum_sampled_J=minimum,
        definition='Integral of J-1 over the fixed fully damaged reference band divided by the reference period. This is a volume-equivalent measure, not a uniform physical slit width.',
        bindings={str(rp):digest(rp),str(path):digest(path)})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('cases',nargs='+');parser.add_argument('--name',required=True);args=parser.parse_args()
    result=dict(scope='Finite volume-equivalent opening diagnostic; no mass-history or mechanical-equilibrium claim',cases=[measure(name) for name in args.cases],driver_sha256=digest(Path(__file__)))
    Path('validation/evidence/reference-model',args.name+'.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
