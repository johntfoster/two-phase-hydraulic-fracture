"""Compare measured damage-tip conventions at fixed pressure and sample points.

This tests a diagnostic's contour sensitivity. It changes no plotted target,
material parameter, physical crack definition or acceptance condition.
"""
from pathlib import Path
import json,os
import numpy as np
from kgd_elastic_trace_reference import fields
from diagnose_kgd_elastic_compliance_r1 import metrics
from verify_kgd_bracket_prefix import checked,sha


def main():
    os.sched_setaffinity(0,{0});os.nice(10)
    E=Path('validation/evidence/reference-model');source=E/'KGD-three-target-elastic-compliance-r1.json';r=checked(source);assert r['diagnostic_completed'];case=r['case'];execution=E/(case+'.json');run=checked(execution);p=run['parameters'];profile_path=E/(case+'-qualified-profiles-r1.json');profile=checked(profile_path)
    records=[]
    for old in r['records']:
        points=np.asarray(old['reference_points']);actual=np.asarray(old['displacement_increment']);d=np.asarray(old['sampled_damage']);mask=d<=.01;k=old['state'];pressure=old['pressure_over_sigma0']*p['sigma0'];rows=[]
        for threshold in ['0.25','0.5','0.75']:
            a=float(profile['reference_coordinate_tip_threshold_histories'][threshold][k]);ref=fields(points[:,0],points[:,1],a,pressure,p['Eprime'],p['nu']);u=np.column_stack([ref['ux'],ref['uy']]);rows.append(dict(damage_contour=float(threshold),reference_tip=a,**metrics(actual[mask],u[mask])))
        # This unloaded1D-tail shift is a hypothesis, not a measured crack tip.
        a=old['half_damage_reference_tip']-p['ell_s']*np.log(2);assert a>0;ref=fields(points[:,0],points[:,1],a,pressure,p['Eprime'],p['nu']);u=np.column_stack([ref['ux'],ref['uy']])
        records.append(dict(state=k,normalized_injected_volume=old['normalized_injected_volume'],same_sample_points_and_pressure=True,measured_contour_comparisons=rows,unloaded_exponential_tail_hypothesis=dict(assumed_tip= float(a),assumed_shift=float(p['ell_s']*np.log(2)),measured_physical_tip=False,**metrics(actual[mask],u[mask]))))
    dependencies=[Path(__file__),source,execution,profile_path,Path('validation/reference_model/wilson_landis/diagnose_kgd_elastic_compliance_r1.py'),Path('validation/reference_model/wilson_landis/kgd_elastic_trace_reference.py')]
    out=E/'KGD-three-target-elastic-contour-sensitivity-r1.json';assert not out.exists();out.write_text(json.dumps(dict(scope=__doc__,diagnostic_completed=True,case=case,records=records,original_half_damage_target_selection_preserved=True,nominal_Gc_recalibrated=False,physical_crack_tip_or_opening_identified=False,pressure_gap_cause_proven=False,canonical_manuscript_changed=False,bindings={str(p):sha(p) for p in dependencies}),indent=2)+'\n');print(out)
    for row in records:print(row['state'],[(x['damage_contour'],x['reference_tip'],x['relative_sampled_displacement_difference']) for x in row['measured_contour_comparisons']],row['unloaded_exponential_tail_hypothesis']['relative_sampled_displacement_difference'])

if __name__=='__main__':main()
