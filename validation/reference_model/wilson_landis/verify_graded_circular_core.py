"""Check full-profile graded-core geometry and prescribed transverse damage energy.

No finite solid, damage equilibrium, mass or flow equation is solved here.
The source-spacing region stays fixed while the transverse fine core expands.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

from graded_circular_core import quarter_disk_axes
from rectangular_circular_mesh import quarter_disk
from stage_full_kgd_domains import geometry


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    root=Path('build/reference-model/wilson-landis')/a.name
    output=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not root.exists() and not output.exists();root.mkdir(parents=True)
    original=root/'uniform-original.msh';generalized=root/'uniform-axes.msh'
    quarter_disk(original,9.,4.,30.,18,8,24)
    quarter_disk_axes(generalized,np.linspace(0,9,19),np.linspace(0,4,9),30.,24)
    assert original.read_bytes()==generalized.read_bytes()
    records=[];paths=[original,generalized,Path(__file__)]
    for h in [.5,.2]:
        core=list(np.arange(0,4+h/2,h));step=h
        while core[-1]<12-1e-12:
            step*=1.15;core.append(min(12.,core[-1]+step))
        for radius in [160.,320.]:
            path=root/f'h{h:g}-R{radius:g}-core12.msh'
            points,cells,boundary=quarter_disk_axes(path,np.linspace(0,120,round(120/h)+1),core,radius,24)
            result=geometry(points,cells,boundary,radius)
            passed=bool(result['minimum_sampled_reference_jacobian']>0 and result['relative_area_error']<1e-4
                and result['relative_outer_radius_error']<1e-4 and result['conforming_shared_midsides']
                and result['complete_boundary_coverage'])
            ids=np.unique(cells[:,:4]);axis=np.sort(points[ids[abs(points[ids,0])<1e-10],1]);assert axis[0]==0 and axis[-1]==radius
            ell=2.;d=np.exp(-axis/ell);dy=np.diff(axis);left,right=d[:-1],d[1:]
            integral=float(np.sum(dy*(left*left+left*right+right*right)/(3*ell)+ell*(right-left)**2/dy))
            expected=np.r_[core,12+np.expm1(np.linspace(0,np.log(4.),25))[1:]*(radius-12)/3]
            assert np.max(abs(axis-expected))<1e-11
            records.append(dict(spacing=h,radius=radius,core_half_width=120.,core_y_edges=core,
                cells=len(cells),nodes=len(points),geometry=result,geometry_passed=passed,
                prescribed_exponential_Q1_energy=integral,
                prescribed_exponential_relative_energy_excess=integral/(1-np.exp(-radius))-1,
                whole_source_profile_x_extent_covered=True))
            paths.append(path)
    paths += [Path(__file__).with_name(n+'.py') for n in
              ['graded_circular_core','rectangular_circular_mesh','stage_full_kgd_domains','circular_kgd_fields']]
    passed=all(r['geometry_passed'] for r in records)
    output.write_text(json.dumps(dict(scope=__doc__,passed=passed,
        uniform_fixture_byte_identical_to_original=True,records=records,
        near_crack_uniform_core_y_extent=4.,graded_core_y_extent=12.,normal_growth_factor=1.15,
        source_near_crack_spacing=.2,radial_layers=24,
        material_equilibrium_transport_or_opening_resolution_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output,passed,[(r['spacing'],r['radius'],r['cells']) for r in records],flush=True)
    assert passed


if __name__=='__main__':
    main()
