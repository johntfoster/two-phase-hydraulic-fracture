"""Partition a closed benchmark's fluid-volume increase by saved damage.

Use the independently qualified extended-precision mineral-volume reader.
This is a diagnostic of finite-porosity benchmark inputs, not a no-leakoff
reference solution or proof of Wilson--Landis agreement. Fixed-cell groups
use the maximum initial/final Q1 vertex damage; they are not crack surfaces.
"""
from pathlib import Path
import argparse
import json
import numpy as np

from verify_circular_control_mass_precision import ExtendedFields as DirectExtendedFields, qualify
from audit_circular_native_control import ControlFields, sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    f=DirectExtendedFields(a.case);qualification=qualify(f.data);assert qualification['passed']
    elements=np.arange(len(f.conn));delta=np.zeros(len(elements),dtype=np.longdouble);volumes=np.zeros_like(delta)
    order=f.p.get('quadrature_order','FIFTH');q,w=np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[order])
    for x,wx in zip(q,w):
        for y,wy in zip(q,w):
            initial=f.state(0,elements,x,y,material=True);final=f.state(len(f.times)-1,elements,x,y,material=True)
            dv=np.asarray(wx*wy*initial['reference_det'],dtype=np.longdouble)
            delta+=dv*(final['water_volume']-initial['water_volume']);volumes+=dv
    total=np.sum(delta,dtype=np.longdouble);expected=np.longdouble(f.p['source_quarter_rate'])*(np.longdouble(f.times[-1])-np.longdouble(f.times[0]))
    assert expected>0
    defect=float(abs(total-expected)/expected);passed=defect<2e-6
    damage=np.maximum(f.nodal['d'][0,f.conn[:,:4]].max(axis=1),f.nodal['d'][-1,f.conn[:,:4]].max(axis=1))
    records=[]
    for threshold in [.001,.01,.05,.1]:
        near=damage<=threshold;amount=np.sum(delta[near],dtype=np.longdouble)
        records.append(dict(maximum_vertex_damage=threshold,selected_elements=int(near.sum()),reference_area=float(volumes[near].sum()),fluid_volume_increase=float(amount),fraction_of_injected_volume=float(amount/expected),complement_volume_increase=float(np.sum(delta[~near],dtype=np.longdouble))))
    storage=(f.p['reference_solid_fraction']-f.p['K']/f.p['K_s'])/f.p['K_s']
    assert np.isclose(storage,f.p['reference_storage'],rtol=2e-14,atol=0)
    diffusion=f.p['permeability']/f.p['viscosity']/storage*f.p['time_scale']
    paths=[Path(__file__),f.receipt_path,f.exodus,Path(__file__).with_name('audit_circular_native_control.py'),Path(__file__).with_name('verify_circular_control_mass_precision.py'),Path(__file__).with_name('circular_kgd_fields.py'),*sorted(ControlFields.dependencies)]
    result=dict(scope=__doc__,case=a.case,passed=passed,scalar_precision_qualification=qualification,
        inherited_field_qualifications=ControlFields.qualifications,total_reference_area=float(volumes.sum()),initial_time=float(f.times[0]),final_time=float(f.times[-1]),comparison_final_time=float(f.times[-1]/f.p['time_scale']),expected_injected_volume=float(expected),measured_volume_increase=float(total),relative_global_volume_defect=defect,global_volume_gate=2e-6,groups=records,
        intact_fixed_strain_storage=storage,intact_fixed_motion_Darcy_diffusivity_per_comparison_time=diffusion,radius_diffusion_time_in_comparison_units=f.p['radius']**2/diffusion,
        diffusivity_scope='Intact zero-damage fixed-solid-motion linearization only; does not establish actual leakage in the moving damaged geometry.',no_leakoff_or_source_figure_agreement_verified=False,bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,'global defect',defect,'groups',records,flush=True);assert passed


if __name__=='__main__':main()
