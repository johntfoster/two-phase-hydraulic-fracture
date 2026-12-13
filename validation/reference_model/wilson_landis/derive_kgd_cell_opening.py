"""Derive a named mesh-channel opening estimate for matched KGD benchmarks.

For the symmetric first element pair, the reference width is2h and mean
normal strain is uy(h)/h, giving the discrete jump estimate2uy(h).
This is the mesh-scale estimate motivated by Wilson--Landis Eq.(4.2),
not independently identified physical crack sides or an item9 aperture.
Keep same-height and sharp-surface analytical references distinct.
"""
from pathlib import Path
import argparse,hashlib,json,re
import numpy as np
from kgd_elastic_trace_reference import fields as elastic_fields

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checked(path):
    r=json.loads(path.read_text())
    for p,h in r['bindings'].items():assert sha(p)==h,p
    return r

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',required=True);parser.add_argument('--profiles',required=True)
    parser.add_argument('--audit-summary',required=True);parser.add_argument('--name',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model')
    paths=[E/(n+'.json') for n in [a.report,a.profiles,a.audit_summary]]
    report,profile,summary=map(checked,paths);assert report['report_completed'] and summary['passed']
    assert report['case']==profile['case']==summary['case']
    for row in summary['stages']:
        path=Path(row['receipt']);assert checked(path)['passed'];paths.append(path)
    run_path=E/(report['case']+'.json');run=checked(run_path);p=run['parameters']
    assert p['beta_s']==p['water_bulk']==0 and p['ell0']==1 and p['printed_trace']
    deck=Path(run['command'][run['command'].index('-i')+1]);text=deck.read_text()
    assert 'brinkman_shear = wilson_landis_flux_gradient' in text
    assert re.search(r'type = DirichletBC\n    variable = uy\n    boundary = symmetry_y\n    value = 0',text)
    reference=E/'KGD-elastic-height-trace-reference-r1.json';assert checked(reference)['passed']
    h=p['spacing'];eta=p['opening_scale'];analytical=report['analytical_same_volume_reference']
    candidates=[dict(profile['endpoint_diagnostic'],kind='endpoint')]
    for target in profile['target_profiles']:
        if target['available']:
            candidates.append(dict(target,kind='target',state=target['selected_accepted_state']))
    rows=[]
    for candidate in candidates:
        matches=[r for r in candidate['traces'] if abs(r['reference_y']-h)<1e-12];assert len(matches)==1
        trace=matches[0];x=np.asarray(trace['reference_x']);absolute=np.asarray(trace['comparison_uy']);increment=np.asarray(trace['comparison_uy_increment'])
        index=candidate['state'];length=analytical['half_length'][index]
        pressure=analytical['pressure_over_sigma0'][index]*p['sigma0']
        surface=2*pressure/p['Eprime']*np.sqrt(np.maximum(length*length-x*x,0))/eta
        same_height=elastic_fields(x,h,length,pressure,p['Eprime'],p['nu'])['uy']/eta
        def metric(value,reference_value):
            norm=float(np.trapezoid(reference_value**2,x));error=float(np.trapezoid((value-reference_value)**2,x))
            return dict(relative_sampled_line_L2_difference=None if norm==0 else float(np.sqrt(error/norm)),maximum_absolute_difference=float(np.max(abs(value-reference_value))))
        rows.append(dict(kind=candidate['kind'],state=index,comparison_time=candidate['comparison_time'],
            reference_half_channel_width=h,reference_x=x.tolist(),
            upper_displacement_estimate_over_eta=increment.tolist(),
            full_jump_increment_estimate_over_eta=(2*increment).tolist(),
            full_jump_absolute_estimate_over_eta=(2*absolute).tolist(),
            deformed_mesh_channel_width=(2*(h+eta*absolute)).tolist(),
            mean_nominal_normal_strain=(eta*absolute/h).tolist(),
            analytic_upper_surface_over_eta=surface.tolist(),analytic_same_height_over_eta=same_height.tolist(),
            estimate_vs_sharp_surface=metric(increment,surface),
            computed_trace_vs_same_height=metric(increment,same_height),
            analytical_height_bias_vs_surface=metric(same_height,surface),
            norm_method='Trapezoidal integration on the declared sampled reference line; no fitted correction or field interpolation',
            target_half_length=candidate.get('target_half_length')))
    paths += [Path(__file__),run_path,deck,reference,Path(__file__).with_name('kgd_elastic_trace_reference.py')]
    record=dict(scope=__doc__,diagnostic_completed=True,case=report['case'],
        estimate_convention='Mean normal strain across the first symmetric reference element pair; width2h, jump2uy(h)',
        geometry_selection_prescribed_by_mesh=True,fitted_to_reference=False,
        source_Figure7_sampling_position_explicitly_specified=False,
        source_Figure6_full_jump_is_twice_Figure7_upper_displacement=True,
        independent_physical_sides_identified=False,item9_opening_resolution_established=False,
        KGD_agreement_established=False,rows=rows,bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(record,indent=2)+'\n');print(out,flush=True)

if __name__=='__main__':main()
