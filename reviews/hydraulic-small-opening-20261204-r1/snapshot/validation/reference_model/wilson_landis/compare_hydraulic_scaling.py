"""Compare coupled finite-material histories at matched hydraulic comparison times.

All fields come from the finite model. Paired differences are observations,
not an independent exact propagation solution or a Wilson--Landis figure pass.
"""
from pathlib import Path
import argparse
import json

import numpy as np

from circular_kgd_fields import Fields
from verify_circular_kgd_mass import sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',nargs='+');p.add_argument('--name',required=True)
    a=p.parse_args();out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    runs=[Fields(case) for case in a.cases];assert len(runs)>=3
    reference=runs[0];vertices=np.unique(reference.conn[:,:4]);normalized=[];bindings={}
    for f in runs:
        eta=f.p.get('opening_scale',1.)
        for key in ['G','K','K_s','reference_solid_fraction','radius','spacing','modes','exterior_G','exterior_K','viscosity']:
            assert f.p[key]==reference.p[key],key
        for key,power in [('Gc',2),('Q_full_per_unit_height',4),('permeability',3)]:
            assert np.isclose(f.p[key]/eta**power,reference.p[key],rtol=1e-13,atol=0),key
        assert np.array_equal(f.points,reference.points) and np.array_equal(f.conn,reference.conn)
        assert np.max(abs(f.times*eta**3-reference.times))<1e-13
        u=np.stack([f.nodal[n] for n in ['ux','uy']],axis=-1)/eta
        pressure=f.nodal['pw'][:,vertices]/eta
        cell_pressure=f.cell['pressure_cell']/eta
        q=np.stack([f.nodal[n] for n in ['qx','qy']],axis=-1)/eta**4
        normalized.append(dict(eta=eta,u=u,u_increment=u-u[0],pressure=pressure,
            pressure_total=f.nodal['pw'][:,f.conn[:,:4]]/eta+cell_pressure[:,:,None],
            pressure_cell=cell_pressure,q=q,damage=f.nodal['d'][:,vertices],
            fluid_inventory_increment=(f.cell['water_mass_cell']-f.cell['water_mass_cell'][0])/eta))
        for path in [f.receipt_path,f.exodus]:bindings[str(path)]=sha(path)
    pairs=[]
    for i in range(len(runs)-1):
        left,right=normalized[i:i+2];quantities={}
        for key in ['u','u_increment','pressure','pressure_total','pressure_cell','q','damage','fluid_inventory_increment']:
            difference=left[key]-right[key]
            scale=max(float(np.linalg.norm(right[key][-1])),1e-30)
            quantities[key]=dict(maximum_absolute_difference=float(np.max(abs(difference))),
                final_relative_discrete_L2_difference=float(np.linalg.norm(difference[-1]))/scale)
        pairs.append(dict(scales=[left['eta'],right['eta']],quantities=quantities))
    ratios={}
    if [r['eta'] for r in normalized[:3]]==[1.,.5,.25]:
        for key in pairs[0]['quantities']:
            old=pairs[0]['quantities'][key]['maximum_absolute_difference']
            new=pairs[1]['quantities'][key]['maximum_absolute_difference']
            ratios[key]=new/old if old else None
    bindings[str(Path(__file__))]=sha(__file__)
    out.write_text(json.dumps(dict(scope=__doc__,cases=a.cases,comparison_times=reference.times.tolist(),
        adjacent_differences=pairs,half_scale_adjacent_difference_ratios=ratios,
        full_propagation_or_mesh_convergence_verified=False,source_figures_reproduced=False,
        bindings=bindings),indent=2)+'\n')
    print(out,ratios)


if __name__=='__main__':main()
