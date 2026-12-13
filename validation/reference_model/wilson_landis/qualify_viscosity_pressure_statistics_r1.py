"""Exclude source-axis-clipped strokes from viscosity pressure error statistics.

Preserve every computed pressure and saved state. Only the comparison with
unresolved printed source strokes is excluded. Their raw digitization and
original comparison reports remain immutable. This does not establish model
agreement or alter numerical acceptance gates.
"""
from pathlib import Path
import argparse
import copy
import json
import numpy as np
from verify_kgd_bracket_prefix import checked,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',required=True);parser.add_argument('--unclipped',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    original_path=E/(args.report+'.json');unclipped_path=E/(args.unclipped+'.json')
    original=checked(original_path);unclipped=checked(unclipped_path)
    assert original['report_completed'] and original['all_six_physical_checks_passed']
    assert original['parameters']['regime']=='viscosity' and original['parameters']['darcy_exponent']==8
    assert unclipped['comparison_completed'] and unclipped['all_six_physical_checks_passed']
    assert original['case']==unclipped['case'] and str(original_path) in unclipped['bindings']
    rows=unclipped['unclipped_saved_states'];excluded=unclipped['excluded_saved_states']
    x=np.asarray([row['volume'] for row in rows]);actual=np.asarray([row['computed_pressure_over_sigma0'] for row in rows])
    center=np.asarray([row['source_midpoint'] for row in rows]);half=np.asarray([(row['source_upper']-row['source_lower'])/2 for row in rows])
    assert len(rows)>1 and excluded and np.all(np.diff(x)>0) and np.all(half>=0)
    assert len(rows)+len(excluded)==original['source_pressure']['compared_saved_states']
    for volume,pressure in zip(x,actual):
        indices=np.flatnonzero(np.asarray(original['comparison_injected_volume'])==volume)
        assert len(indices)==1 and original['inlet_pressure_over_sigma0'][int(indices[0])]==pressure
    delta=actual-center;excess=np.maximum(abs(delta)-half,0)
    result=copy.deepcopy(original)
    result.update(scope=__doc__,original_scientific_scope=original['scope'],
        raw_pressure_comparison_preserved_in=str(original_path),
        source_clipping_qualification=str(unclipped_path),
        source_pressure_startup_point_error_available=False,
        all_computed_pressure_and_volume_values_preserved=True,
        original_physical_gates_unchanged=True,
        source_clipping_margin_is_not_a_model_acceptance_tolerance=True)
    result['source_pressure']=dict(available=True,compared_saved_states=len(rows),
        abscissa=x.tolist(),actual=actual.tolist(),source_center=center.tolist(),source_half_stroke=half.tolist(),
        signed_differences=delta.tolist(),maximum_absolute_difference=float(max(abs(delta))),
        maximum_excess_outside_source_stroke=float(max(excess)),
        root_mean_square_over_source_maximum=float(np.sqrt(np.mean(delta*delta))/max(abs(center))),
        source_values_linearly_interpolated=True,saved_fields_interpolated=False,
        source_axis_clipping_accounted=True,excluded_saved_states=excluded,
        source_pressure_axis_ceiling=unclipped['source_pressure_ceiling'],
        source_clipping_margin=unclipped['source_clipping_margin'],
        all_bounding_source_strokes_below_clipping_margin=True,
        excluded_intervals_remain_unresolved_not_verified_agreement=True)
    assert result['comparison_injected_volume']==original['comparison_injected_volume']
    assert result['inlet_pressure_over_sigma0']==original['inlet_pressure_over_sigma0']
    assert result['source_half_length_by_damage_threshold']==original['source_half_length_by_damage_threshold']
    result['KGD_agreement_verified']=False
    paths=[Path(__file__),original_path,unclipped_path,*map(Path,original['bindings']),*map(Path,unclipped['bindings'])]
    result['bindings']={str(path):sha(path) for path in dict.fromkeys(paths)}
    output=E/(args.name+'.json');assert not output.exists();output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,'resolved',len(rows),'excluded',len(excluded),'max absolute gap',result['source_pressure']['maximum_absolute_difference'])


if __name__=='__main__':main()
