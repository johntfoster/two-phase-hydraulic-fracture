"""Compare damage wakes after the exact-history coarse/fine KGD check passes.

Keep damage-band widths and deformed normal cell spacing separate. These
apparent-viscosity benchmark fields identify no physical crack walls and do
not qualify physical-viscosity opening resolution. Each profile is sampled
at the same fraction of its measured half-damage tip at a matched volume.
"""
from pathlib import Path
import argparse,json,os
import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from verify_kgd_bracket_prefix import checked,sha

def crossing(y,d,threshold):
    if d[0]<threshold:return 0.
    below=np.flatnonzero(d<threshold)
    if not len(below):return None
    i=int(below[0]);assert i>0
    return float(y[i-1]+(y[i]-y[i-1])*(d[i-1]-threshold)/(d[i-1]-d[i]))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--comparison',required=True);p.add_argument('--name',required=True);p.add_argument('--cpu',type=int,default=14);a=p.parse_args();os.sched_setaffinity(0,{a.cpu});E=Path('validation/evidence/reference-model');source=E/(a.comparison+'.json');comparison=checked(source)
    assert comparison['passed'] and comparison['all_inherited_normalized_time_schedules_match'] and comparison['same_loaded_library'];records=[];paths=[Path(__file__),source,Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('rectangular_core_lookup.py')]
    for row in comparison['records']:
        f=Fields(row['case']);k=row['state'];tip=row['tip'];core=RectangularCore(f.X,f.p['core_half_width'],f.p['core_height']);ell=f.p['ell_s'];h=float(core.y[1]-core.y[0]);assert h==f.p['spacing'];profiles=[]
        for fraction in [.1,.25,.5,.75,.9]:
            y=core.y.copy();x=np.full_like(y,fraction*tip);e,xi,eta=core.locate(x,y);s=f.state(k,e,xi,eta);d=s['d'];u=np.einsum('en,eni->ei',s['N'],f.u[k,e]);current=np.column_stack([x,y])+u;normal=current[:,1]-current[0,1]
            assert np.all(np.diff(normal)>0)
            profiles.append(dict(reference_x_over_tip=fraction,reference_x=float(x[0]),reference_y=y.tolist(),current_position=current.tolist(),damage=d.tolist(),first_off_axis_damage=float(d[1]),first_reference_normal_spacing=h,first_deformed_normal_spacing=float(normal[1]-normal[0]),first_deformed_chord_length=float(np.linalg.norm(current[1]-current[0])),reference_damage_half_widths={str(v):crossing(y,d,v) for v in [.95,.75,.5,.25]},deformed_normal_damage_half_widths={str(v):crossing(normal,d,v) for v in [.95,.75,.5,.25]},unloaded_AT2_reference_half_widths={str(v):float(-ell*np.log(v)) for v in [.95,.75,.5,.25]},physical_opening_identified=False))
        records.append(dict(case=row['case'],state=k,normalized_volume=row['matched_volume'],tip=tip,spacing=h,ell_s=ell,normalized_inlet_pressure=row['inlet_pressure_over_sigma0'],profiles=profiles));paths += [f.receipt_path,f.exodus]
    result=dict(scope=__doc__,passed=True,matched_loading_history_verified=True,same_loaded_application_verified=True,records=records,band_width_definition='first threshold crossing along the sampled reference-normal line; interpolated Q1 damage',deformed_spacing_measured_independently=True,pressure_gap_cause_proven=False,full_KGD_convergence_verified=False,physical_viscosity_gate9_qualified=False,bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
