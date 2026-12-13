"""Locate temporal flux differences without changing the global acceptance gate.

Integrate the same reference-volume Q2 flux norm as the timestep comparison.
Section fluxes use the Piola transform on fixed reference cuts in the actual
rectangular core. These cuts are not identified physical crack surfaces.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparison',required=True);parser.add_argument('--name',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model')
    path=E/(a.comparison+'.json');comparison=json.loads(path.read_text())
    for p,h in comparison['bindings'].items():assert sha(p)==h,p
    fields=[Fields(comparison[k]) for k in ['coarse_case','fine_case']]
    c,f=fields;np.testing.assert_array_equal(c.conn,f.conn);np.testing.assert_array_equal(c.points,f.points)
    assert abs(c.times[-1]-f.times[-1])<1e-10
    ids=np.arange(len(c.conn));q,w=np.polynomial.legendre.leggauss(3)
    error=np.zeros(len(ids));norm=np.zeros(len(ids));volume=np.zeros(len(ids))
    for x,wx in zip(q,w):
        for y,wy in zip(q,w):
            left,right=[g.state(-1,ids,x,y) for g in fields]
            dv=wx*wy*right['reference_det'];delta=left['q']-right['q']
            error+=dv*np.sum(delta*delta,axis=1);norm+=dv*np.sum(right['q']**2,axis=1);volume+=dv
    relative=float(np.sqrt(error.sum()/norm.sum()))
    np.testing.assert_allclose(relative,comparison['metrics']['relative_volume_flux']['relative_L2_difference'],rtol=1e-13)
    maximum_damage=np.max(f.nodal['d'][-1,f.conn[:,:4]],axis=1)
    groups=[]
    for lower,upper in [(0,.001),(.001,.1),(.1,.5),(.5,.9),(.9,1.0000001)]:
        selected=(maximum_damage>=lower)&(maximum_damage<upper)
        groups.append(dict(maximum_vertex_damage_range=[lower,upper],cells=int(selected.sum()),
            fraction_of_squared_flux_error=float(error[selected].sum()/error.sum()),
            fraction_of_fine_squared_flux_norm=float(norm[selected].sum()/norm.sum())))
    core=RectangularCore(f.X,f.p['core_half_width'],f.p['core_height'])
    # Integrate over every actual core y interval; the three-point rule is
    # exact for affine Q2 reference geometry and polynomial Piola flux.
    centers=(core.y[1:]+core.y[:-1])/2;half=np.diff(core.y)/2
    sections=[]
    for x in [1.,3.,5.,6.,7.,8.,10.]:
        flux=np.zeros(2);difference_squared=0.;fine_squared=0.
        for z,wz in zip(q,w):
            elements,xi,eta=core.locate(np.full(len(centers),x),centers+half*z)
            values=[g.state(-1,elements,xi,eta) for g in fields]
            for j,s in enumerate(values):flux[j]+=float((half*wz)@s['W'][:,0])
            delta=values[0]['W'][:,0]-values[1]['W'][:,0]
            difference_squared+=float((half*wz)@(delta**2));fine_squared+=float((half*wz)@(values[1]['W'][:,0]**2))
        sections.append(dict(reference_x=x,reference_y_range=[float(core.y[0]),float(core.y[-1])],
            upper_core_integrated_Piola_flux=flux.tolist(),
            absolute_integrated_flux_difference=float(abs(flux[0]-flux[1])),
            relative_integrated_flux_difference=None if flux[1]==0 else float(abs(flux[0]-flux[1])/abs(flux[1])),
            relative_section_L2_difference=None if fine_squared==0 else float(np.sqrt(difference_squared/fine_squared))))
    paths=[Path(__file__),path,Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('rectangular_core_lookup.py')]
    for g in fields:paths += [g.receipt_path,g.exodus]
    result=dict(scope=__doc__,diagnostic_completed=True,comparison_passed=comparison['passed'],
        original_flux_gate_unchanged=True,global_relative_flux_L2_difference=relative,
        partition_by_final_maximum_vertex_damage=groups,sections=sections,
        physical_crack_surfaces_identified=False,KGD_validation_established=False,
        bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
