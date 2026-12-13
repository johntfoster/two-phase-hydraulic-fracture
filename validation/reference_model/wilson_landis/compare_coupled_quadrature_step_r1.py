"""Compare independently qualified one-step quadrature solutions.

This measures coupled integration sensitivity from a shared accepted state.
It establishes neither full-history convergence nor the cause of a published
pressure discrepancy.
"""
from pathlib import Path
import json
import os
import re
import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from extract_graded_circular_kgd_profiles_r2 import tips
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked,sha


def main():
    os.sched_setaffinity(0,{12})
    E=Path('validation/evidence/reference-model')
    plan_path=E/'KGD-coarse-coupled-quadrature-step-r4-plan.json'
    plan=checked(plan_path)
    source=Fields(plan['source_case'])
    output=E/'KGD-coarse-coupled-quadrature-step-r1-comparison.json'
    assert not output.exists()
    paths=[Path(__file__),plan_path,source.receipt_path,source.exodus]
    x=np.linspace(0,min(40.,source.p['core_half_width']),321)
    core=RectangularCore(source.X,source.p['core_half_width'],source.p['core_height'])
    heights=[.5,1.,2.];locations=[core.locate(x,y) for y in heights]
    rows=[];decks=[]
    for case in plan['cases']:
        suite_path=E/(case+'-actual-rule-six-checks-r1.json'); suite=checked(suite_path)
        assert suite['passed'] and suite['six_physical_checks_passed']
        assert suite['physical_tolerances_unchanged'] and suite['exact_native_replay_verified']
        assessment_path=E/(case+'-field-assessment-r1.json'); assessment=checked(assessment_path)
        assert assessment['passed'] and assessment['all_initial_primary_DOFs_and_scalars_exact']
        native_path=E/(case+'-end-native-readback-r1.json'); assert checked(native_path)['exact_native_replay_verified']
        f=Fields(case); assert f.receipt['exit_code']==0 and f.receipt['all_ranks_library_verified']
        np.testing.assert_array_equal(f.X,source.X)
        np.testing.assert_array_equal(f.conn,source.conn)
        np.testing.assert_array_equal(f.times,plan['physical_interval'])
        assert f.p['beta_s']==0 and f.p['quadrature_sensitivity_control']
        traces=[]
        for y,(elements,xi,eta) in zip(heights,locations):
            N=f.state(-1,elements,xi,eta)['N']
            now=np.einsum('en,eni->ei',N,f.u[-1,elements])[:,1]
            unloaded=np.einsum('en,eni->ei',N,source.u[0,elements])[:,1]
            traces.append(dict(reference_y=y,reference_x=x.tolist(),
                normalized_uy_increment=((now-unloaded)/f.p['opening_scale']).tolist()))
        deck=Path(f.receipt['command'][f.receipt['command'].index('-i')+1]);decks.append(deck.read_text())
        log=Path('.agent-runtime/reference-model/wilson-landis')/case/(case+'.log')
        text=re.sub(r'\x1b\[[0-9;]*m','',log.read_text())
        residuals=re.findall(r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)',text,re.M)
        assert residuals and text.count('Solve Converged!')==1
        rows.append(dict(case=case,quadrature_points_per_axis=f.p['quadrature_points_per_axis'],
            library_sha256=f.receipt['library_sha256'],normalized_endpoint=float(f.times[-1]/f.p['time_scale']),
            normalized_pressure=float((f.global_values['pressure_continuous'][-1]+f.global_values['pressure_enrichment'][-1])/f.p['sigma0']),
            half_damage_tip=float(tips(f,.5)[-1]),reference_height_traces=traces,
            initial_projected_residual=float(residuals[0][1]),final_projected_residual=float(residuals[-1][1]),
            Newton_updates=int(residuals[-1][0])))
        paths += [suite_path,assessment_path,native_path,f.receipt_path,f.exodus,deck,log]
    assert rows[0]['library_sha256']==rows[1]['library_sha256']
    for title in ['Problem','Mesh','Variables','AuxVariables','ICs','Materials','Kernels','DGKernels','BCs',
                  'Bounds','ScalarKernels','DiracKernels','UserObjects','AuxKernels','Functions','Postprocessors','Dampers','Outputs']:
        assert section(decks[0],title)==section(decks[1],title),title
    assert section(decks[0],'Executioner').replace('    order = FIFTH\n','    order = NINTH\n')==section(decks[1],'Executioner')
    pressure=(rows[1]['normalized_pressure']-rows[0]['normalized_pressure'])/rows[0]['normalized_pressure']
    length=(rows[1]['half_damage_tip']-rows[0]['half_damage_tip'])/rows[0]['half_damage_tip']
    comparisons=[]
    for a,b in zip(rows[0]['reference_height_traces'],rows[1]['reference_height_traces']):
        left=np.asarray(a['normalized_uy_increment']);right=np.asarray(b['normalized_uy_increment'])
        comparisons.append(dict(reference_y=a['reference_y'],
            relative_L2_difference=float(np.sqrt(np.trapezoid((right-left)**2,x)/np.trapezoid(left**2,x))),
            maximum_absolute_difference=float(np.max(abs(right-left)))))
    result=dict(scope=__doc__,passed=True,records=rows,
        relative_pressure_change=pressure,relative_half_damage_length_change=length,
        displacement_trace_comparisons=comparisons,
        only_declared_Gauss_rule_differs_between_controls=True,
        independent_six_checks_and_exact_native_replays_passed=True,
        shared_initial_state_is_three_point_history=True,
        full_history_quadrature_convergence_verified=False,
        cause_of_published_pressure_gap_established=False,
        reference_height_traces_are_not_physical_aperture=True,
        full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,'relative pressure change',pressure,'length change',length,flush=True)


if __name__=='__main__':
    main()
