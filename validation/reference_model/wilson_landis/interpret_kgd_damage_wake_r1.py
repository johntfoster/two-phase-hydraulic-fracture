"""Summarize the measured diffuse damage wake without fitting toughness.

The comparison profile exp(-y/ell) minimizes the unloaded 1D AT2 surface
functional with unit center value. The coupled fracture need not minimize this
component alone. Its offset is a damage-shape diagnostic, not an aperture or
a measured critical energy release rate. No pressure-gap cause is proved.
"""
from pathlib import Path
import json
import numpy as np
from verify_kgd_bracket_prefix import checked,sha

def main():
    E=Path('validation/evidence/reference-model');source=E/'KGD-main-damage-energy-partition-r1.json';r=checked(source);assert r['passed'];records=[]
    for rec in r['records']:
        shape=[]
        for p in rec['wake_damage_profiles']:
            y=np.array(p['reference_y']);d=np.array(p['damage']);ell=2.;h=.5
            np.testing.assert_allclose(np.exp(-y/ell),p['stationary_unit_peak_AT2_profile'],rtol=1e-14,atol=1e-15)
            delta=np.diff(y);local=float(np.sum(delta*(d[:-1]**2+d[:-1]*d[1:]+d[1:]**2)/(3*ell)));normal=float(np.sum(ell*np.diff(d)**2/delta));tail=float(d[-1]**2)
            fit=(y>=1)&(y<=4)&(d>0);offset=y[fit]+ell*np.log(d[fit]);ih=np.flatnonzero(abs(y-h)<1e-12);assert len(ih)==1
            shape.append(dict(reference_x_over_tip=p['reference_x_over_tip'],damage_at_first_off_axis_node=float(d[ih[0]]),reference_node_spacing=h,damage_at_one_ell=float(np.interp(ell,y,d)),unloaded_AT2_damage_at_one_ell=float(np.exp(-1)),mean_exponential_tail_offset=float(np.mean(offset)),tail_offset_range=[float(offset.min()),float(offset.max())],reference_core_local_energy_over_Gc=local,reference_core_normal_gradient_energy_over_Gc=normal,assumed_exponential_tail_energy_over_Gc=tail,estimated_strip_energy_ratio_with_assumed_tail=local+normal+tail,actual_tail_outside_core_not_measured_by_this_strip=True))
        terms=rec['quadrature'][-1]['two_sided_terms_per_contour_length_over_Gc'];records.append(dict(state=rec['state'],normalized_time=rec['normalized_time'],half_damage_tip=rec['reference_half_damage_tip'],actual_bulk_energy_terms_over_Gc_times_contour_length=terms,ideal_straight_unit_peak_profile_terms=[.5,0.,.5],signed_differences_from_ideal=[terms[0]-.5,terms[1],terms[2]-.5],shape_diagnostics=shape))
    result=dict(scope=__doc__,passed=True,records=records,uniform_Q1_minimum_control_ratios=r['uniform_1D_controls'],most_late_excess_in_local_damage_term=True,midwake_nearly_full_damage_at_first_off_axis_node=True,isolated_spatial_convergence_verified=False,pressure_gap_cause_proven=False,critical_toughness_fitted=False,physical_aperture_inferred=False,next_discriminating_check='Compare these wake shapes for coarse/fine fields with identical accepted loading histories, then later matched KGD stages.',bindings={str(p):sha(p) for p in [Path(__file__),source]})
    out=E/'KGD-main-damage-wake-interpretation-r1.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)
    for row in records:print(row['state'],row['signed_differences_from_ideal'],row['shape_diagnostics'][2])

if __name__=='__main__':main()
