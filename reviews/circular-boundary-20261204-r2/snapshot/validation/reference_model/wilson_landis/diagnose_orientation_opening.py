"""Measure principal strains of the prescribed fixed-channel opening."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from netCDF4 import Dataset,chartostring
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import elastic
from verify_fracture_transport import shapes


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence=Path('validation/evidence/reference-model');records=[]
    for p,q,repeat in ((1,0,96),(2,1,48),(1,1,68)):
        name=f'orientation-printed-p{p}q{q}-a0p01024-repeat{repeat}-width4'
        rp=evidence/(name+'.json');run=json.loads(rp.read_text());assert run['exit_code']==0
        path=Path('build/reference-model/wilson-landis/orientation')/(name+'.e')
        with Dataset(path) as mesh:
            conn=np.asarray(mesh['connect1'][:])-1;xy=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T[conn]
            names=list(chartostring(mesh['name_nod_var'][:]))
            nod={key:np.asarray(mesh[f'vals_nod_var{names.index(key)+1}'][-1])[conn] for key in ('zero','uy','d')}
        u=np.stack([nod['zero'],nod['uy']],axis=-1);nodes,weights=np.polynomial.legendre.leggauss(3)
        minimum=0.;compression_area=fully_damaged_area=energy=shear=0.
        for e in range(len(conn)):
            if np.min(nod['d'][e,:4])<1-1e-12:continue
            for x,wx in zip(nodes,weights):
                for y,wy in zip(nodes,weights):
                    N,G,L,B=shapes(x,y,2.);reference=xy[e].T@G;weight=wx*wy*np.linalg.det(reference)
                    gradient=u[e].T@(G@np.linalg.inv(reference));F=np.eye(3);F[:2,:2]+=gradient
                    principal=.5*np.log(np.linalg.eigvalsh(F.T@F));minimum=min(minimum,float(principal.min()))
                    fully_damaged_area+=weight;compression_area+=weight*(principal.min()<-1e-10)
                    energy+=weight*elastic(F,1.,.375,.625,1.01);shear=max(shear,abs(float(gradient[1,0])))
        if q==0:assert abs(minimum)<1e-12 and energy<1e-20
        else:assert minimum<-1e-4 and energy>0
        records.append(dict(case=name,angle_degrees=run['parameters']['angle_degrees'],fully_damaged_reference_area=fully_damaged_area,
            compression_fraction_of_fully_damaged_area=compression_area/fully_damaged_area,minimum_logarithmic_principal_strain=minimum,
            maximum_transverse_displacement_gradient_along_crack=shear,fully_damaged_elastic_energy=energy,
            elastic_energy_per_reference_channel_length=energy/run['parameters']['length'],
            bindings={str(rp):digest(rp),str(path):digest(path)}))
    result=dict(scope='Kinematic diagnostic of prescribed Q1 opening embedded in Q2; no mechanical-equilibrium solve or proof of the cause of source discrepancies',cases=records,
        interpretation='Rotated prescribed openings contain compressive principal strains within fully damaged cells. The active tension/compression split retains an elastic response there. A mechanically relaxed opening must be tested before claiming equivalence to the source geometry; compression alone does not prove disequilibrium.',
        reference_model_sha256=digest(Path('validation/reference_model/model.py')),driver_sha256=digest(Path(__file__)))
    (evidence/'orientation-prescribed-opening-strains.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
