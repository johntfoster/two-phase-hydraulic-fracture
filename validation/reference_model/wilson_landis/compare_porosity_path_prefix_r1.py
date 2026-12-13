"""Compare qualified matched histories on the B0/porosity-constant material path.

Compare every state of the shorter history with the matching saved prefix
of the longer history; use no interpolation or future states. Keep the
reference mesh and normalized comparison times matched. This path removes the
sealed stiffness correction as porosity vanishes. Two solved scales provide
field differences, not a convergence rate or full propagating KGD agreement.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import numpy as np
from circular_kgd_fields import Fields
from verify_circular_control_mass_precision import volume


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    record=json.loads(Path(path).read_text())
    for p,h in record['bindings'].items(): assert sha(p)==h,p
    return record


def section(text,name):
    match=re.search(r'^\['+re.escape(name)+r'\]\n.*?^\[\]\n',text,re.M|re.S)
    assert match,name
    return match[0]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--coarse-summary',required=True);parser.add_argument('--fine-summary',required=True)
    parser.add_argument('--name',required=True);parser.add_argument('--same-case-reader-control',action='store_true')
    a=parser.parse_args();E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    paths=[Path(__file__),Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('verify_circular_control_mass_precision.py')]
    fields=[]
    for label in [a.coarse_summary,a.fine_summary]:
        summary=E/(label+'.json');s=json.loads(summary.read_text())
        assert s['passed']
        assert s.get('original_physical_gates_unchanged',False) or (s.get('damage_constraint_work_accounted',False) and s.get('physical_tolerances_unchanged',False))
        required={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
        stages={row['label']:row for row in s['stages'] if row['label'] in required}
        assert set(stages)==required
        for key,row in stages.items():
            p=Path(row['receipt']);g=checked(p);assert row['exit_code']==0 and g['passed'] and g['case']==s['case']
            if key=='common-damage':assert g['gates']['common_scaled_inactive_damage_l2']==1e-12
            if key=='damage-history':assert g['all_noninitial_saved_states_selected'] and g['all_requested_states_audited']
            if key=='mass':assert g['scalar_precision_qualification']['passed'] and g['original_mass_audit_bytecode_unchanged']
            if key=='work':
                assert g['relative_work_gate']==2e-6
                if s.get('damage_constraint_work_accounted',False):
                    assert g['all_noninitial_saved_states_audited'] and g['original_records_unchanged']
            if key=='admissibility':assert g['raw_fields_used_without_clipping']
            paths.append(p)
        f=Fields(s['case']);run=checked(f.receipt_path);assert run['exit_code']==0 and run['all_ranks_library_verified']
        assert f.p['beta_s']==0 and f.p['water_bulk']==0 and f.p['regime']=='toughness'
        assert abs(f.times[-1]-f.p['end'])<1e-10
        paths += [summary,f.receipt_path,f.exodus,Path(run['command'][run['command'].index('-i')+1])]
        fields.append(f)
    c,f=fields;p,q=c.p,f.p;eta0,eta1=p['opening_scale'],q['opening_scale']
    if a.same_case_reader_control:
        assert a.coarse_summary==a.fine_summary and eta0==eta1
    else:assert eta0>eta1>0
    assert c.receipt['library_sha256']==f.receipt['library_sha256']
    np.testing.assert_array_equal(c.conn,f.conn);np.testing.assert_array_equal(c.points,f.points)
    assert len(c.times) >= len(f.times) > 1
    frames = len(f.times)
    np.testing.assert_allclose(c.times[:frames]/p['time_scale'],f.times/q['time_scale'],rtol=1e-12,atol=1e-16)
    for key in ['G','K','Eprime','nu','ell0','ell_s','radius','modes','core_half_width','core_height','spacing',
                'darcy_exponent','viscosity','comparison_Q','comparison_permeability','printed_trace','apparent_viscosity_geometry',
                'pressure_row_scaling_factor','nl_abs_tol','nl_rel_tol','optimal_iterations','iteration_window','growth_factor','cutback_factor']:
        assert p[key]==q[key],(key,p[key],q[key])
    invariant_checks={}
    functions=dict(porosity_coefficient=lambda z:(1-z['reference_solid_fraction'])/np.sqrt(z['opening_scale']),
        B_to_porosity=lambda z:z['intact_B']/(1-z['reference_solid_fraction']),
        storage_coefficient=lambda z:z['reference_storage']/((1-z['reference_solid_fraction'])*(1-z['intact_B'])),
        fracture_coefficient=lambda z:z['Gc']/z['opening_scale']**2,
        injection_coefficient=lambda z:z['Q_full_per_unit_height']/z['opening_scale']**4,
        permeability_coefficient=lambda z:z['permeability']/z['opening_scale']**3,
        cutoff_coefficient=lambda z:(z['cutoff_stretch']-1)/z['opening_scale'],
        time_coefficient=lambda z:z['time_scale']*z['opening_scale']**3)
    for key,fn in functions.items():
        first,second=fn(p),fn(q);defect=abs(first-second)/abs(first);assert defect<1e-9,(key,defect)
        invariant_checks[key]=dict(coarse=first,fine=second,relative_difference=defect)
    for z in [p,q]:
        solid=z['reference_solid_fraction'];actual=(solid-z['K']/z['K_s'])/z['K_s']
        assert actual>0 and np.isclose(actual,z['reference_storage'],rtol=1e-12,atol=0)
    inputs=[Path(x.receipt['command'][x.receipt['command'].index('-i')+1]).read_text() for x in fields]
    unchanged_sections=['Kernels','DGKernels','ScalarKernels','BCs','Bounds']
    for name in unchanged_sections:assert section(inputs[0],name)==section(inputs[1],name),name
    elements=np.arange(len(c.conn));nodes,weights=np.polynomial.legendre.leggauss(3)
    accum=[{} for _ in f.times];maximum_root=0.
    for xi,wx in zip(nodes,weights):
        for zeta,wy in zip(nodes,weights):
            zero=[field.state(0,elements,xi,zeta) for field in fields]
            initial_volume=[]
            def precise(field,k,s):
                nonlocal maximum_root
                ld=np.longdouble
                H=np.einsum('eni,enj->eij',field.u[k],s['G'],dtype=ld)
                damage=np.einsum('en,en->e',s['P'],field.nodal['d'][k,field.conn[:,:4]],dtype=ld)
                grad=np.einsum('enj,en->ej',s['B'],field.nodal['d'][k,field.conn[:,:4]],dtype=ld)
                pressure=np.einsum('en,en->e',s['P'],field.nodal['pw'][k,field.conn[:,:4]],dtype=ld)+np.asarray(field.cell['pressure_cell'][k],dtype=ld)
                val,residual=volume(H,damage,grad,pressure,field.data);maximum_root=max(maximum_root,residual);return val
            for field,s in zip(fields,zero):initial_volume.append(precise(field,0,s))
            dv=np.asarray(wx*wy*zero[0]['reference_det'],dtype=np.longdouble)
            for k in range(frames):
                values=[]
                for field,s0,v0 in zip(fields,zero,initial_volume):
                    s=field.state(k,elements,xi,zeta);eta=field.p['opening_scale']
                    u=np.einsum('en,eni->ei',s['N'],field.u[k]-field.u[0])/eta
                    values.append(dict(displacement_increment=u,relative_volume_flux=s['q']/eta**4,
                        EG_pressure=s['pressure']/eta,damage=s['d'],damage_increment=s['d']-s0['d'],
                        fluid_volume_increment=(precise(field,k,s)-v0)/eta))
                for key in values[0]:
                    left,right=[np.asarray(v[key],dtype=np.longdouble) for v in values];delta=left-right
                    squares=lambda v:np.sum(v*v,axis=-1) if v.ndim>1 else v*v
                    row=accum[k].setdefault(key,dict(squared_difference=np.longdouble(0),squared_fine=np.longdouble(0),maximum_absolute_difference=0.))
                    row['squared_difference']+=np.sum(dv*squares(delta));row['squared_fine']+=np.sum(dv*squares(right))
                    row['maximum_absolute_difference']=max(row['maximum_absolute_difference'],float(np.max(abs(delta))))
    records=[]
    for k,metrics in enumerate(accum):
        result={}
        for key,row in metrics.items():
            error=float(np.sqrt(row['squared_difference']));norm=float(np.sqrt(row['squared_fine']))
            result[key]=dict(absolute_reference_volume_L2_difference=error,fine_reference_volume_L2_norm=norm,
                relative_L2_difference=None if norm==0 else error/norm,maximum_absolute_difference=row['maximum_absolute_difference'])
        records.append(dict(saved_state=k,comparison_time=float(c.times[k]/p['time_scale']),metrics=result))
    if a.same_case_reader_control:assert all(v['absolute_reference_volume_L2_difference']==0 for row in records for v in row['metrics'].values())
    result=dict(scope=__doc__,report_completed=True,coarse_case=c.receipt_path.stem,fine_case=f.receipt_path.stem,
        eta_coarse=eta0,eta_fine=eta1,same_case_reader_control=a.same_case_reader_control,invariant_checks=invariant_checks,
        parameter_path='B0/porosity fixed; storage follows the reference law',
        identical_mesh_and_matched_saved_times=True,identical_input_sections=unchanged_sections,records=records,
        source_history_frame_counts=[len(c.times),len(f.times)],
        every_shorter_saved_state_compared=True,longer_history_future_states_used=False,
        states_or_fields_interpolated=False,
        maximum_extended_mineral_root_residual=maximum_root,background_porosity_removed_by_initial_volume_subtraction=True,
        asymptotic_rate_established=False,propagating_KGD_agreement_verified=False,spatial_temporal_exterior_convergence_verified=False,
        bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,'report completed; same-case control',a.same_case_reader_control,flush=True)


if __name__=='__main__':main()
