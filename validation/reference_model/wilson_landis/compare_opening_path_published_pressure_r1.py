"""Compare the qualified joint-path endpoints with the published pressure stroke.

Use the matching Darcy exponent and interpolate only the digitized numerical
curve, never saved fields. Two joint-path scales isolate no finite-strain
error and establish no mesh/time convergence or full figure agreement.
"""
from pathlib import Path
import json
import numpy as np
from compare_completed_kgd_observables import differences
from verify_kgd_bracket_prefix import checked,sha


def main():
    E=Path('validation/evidence/reference-model')
    source=E/'KGD-eta0p01-vs0p005-observables-through0p51002-r1.json';report=checked(source)
    assert report['report_completed'] and report['all_43_accepted_states_used']
    paths=[Path(__file__),source,Path(__file__).with_name('compare_completed_kgd_observables.py')]
    records=[]
    for row in report['records']:
        run_path=E/(row['case']+'.json');run=checked(run_path);paths.append(run_path)
        exponent=run['parameters']['darcy_exponent']
        curve=Path('references/data/wilson-landis-published-curves')/f'fig6-toughness-pressure-{exponent}.csv';paths.append(curve)
        data=np.genfromtxt(curve,delimiter=',',names=True)
        x=np.array(row['normalized_volume']);actual=np.array(row['inlet_pressure_over_sigma0'])
        comparison=differences(x,actual,data['volume'],data['value'],data['half_stroke_width'])
        assert comparison['available'] and comparison['abscissa'][-1]==x[-1]
        center=comparison['source_center'][-1];stroke=comparison['source_half_stroke'][-1];delta=float(actual[-1]-center)
        records.append(dict(case=row['case'],opening_scale=row['opening_scale'],darcy_exponent=exponent,all_six_physical_audits_passed=row['all_six_physical_audits_passed'],comparison=comparison,endpoint=dict(normalized_volume=float(x[-1]),normalized_inlet_pressure=float(actual[-1]),published_digitized_center=center,published_line_half_width=stroke,signed_difference=delta,relative_difference=delta/center,outside_digitized_line=abs(delta)>stroke)))
    assert records[0]['darcy_exponent']==records[1]['darcy_exponent']
    coarse,fine=[r['endpoint'] for r in records]
    shift=fine['normalized_inlet_pressure']-coarse['normalized_inlet_pressure']
    result=dict(scope=__doc__,report_completed=True,records=records,signed_endpoint_shift_fine_minus_coarse=shift,relative_endpoint_shift_using_coarse=shift/coarse['normalized_inlet_pressure'],joint_path_shift_smaller_than_published_gap=abs(shift)<abs(fine['signed_difference']),finite_strain_effect_isolated=False,discretization_or_boundary_cause_proven=False,late_KGD_gap_explained=False,full_KGD_agreement_verified=False,bindings={str(p):sha(p) for p in paths})
    out=E/'KGD-joint-opening-path-published-pressure-through0p51002-r1.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out,json.dumps([r['endpoint'] for r in records],indent=2))


if __name__=='__main__':main()
