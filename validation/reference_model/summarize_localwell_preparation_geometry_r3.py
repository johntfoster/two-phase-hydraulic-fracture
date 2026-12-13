"""Render qualified static geometry diagnostics without claiming resolved flow."""
from pathlib import Path
import json,csv,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha

def main():
 E=Path('validation/evidence/reference-model');first=E/'localwell-qualified-preparations-normal-geometry-r1.json';second=E/'localwell-qualified-preparations-central-limits-r1.json';plan_path=E/'localwell-preparation-central-limits-plan-r1.json'
 a,b,plan=[checked(p) for p in [first,second,plan_path]];assert a['measurement_completed'] and b['measurement_completed']
 assert all(r['central_candidate_sampling_consistent'] for r in b['central_limits'])
 cache=Path('.archive/localwell-normal-geometry-binding-repair-20261210-r1/progress.json');assert a['records']==json.loads(cache.read_text())
 rows=[]
 for level in [14,106]:
  central=next(r['summary'] for r in b['records'] if r['summary']['level']==level and r['summary']['reference_station_nd']==3.0005)
  selected=[('centre limit',central)]+[(str(x),next(r['summary'] for r in a['records'] if r['summary']['level']==level and r['summary']['reference_station_nd']==x)) for x in [3.5,3.9]]
  for location,r in selected:
   aperture=r['primary_candidate_opening_m'];height=r['reference_cell_heights_in_candidate_m']['maximum'];h=r['full_current_normal_spacing_m']['maximum'];low,high=r['side_fit_candidate_range_m']
   band=next(v['width'] for v in r['damage_band_width_m'] if v['threshold']==.5)
   rows.append(dict(level=level,location=location,candidate_opening_um=aperture*1e6,fit_minimum_um=low*1e6,fit_maximum_um=high*1e6,
    maximum_reference_height_um=height*1e6,maximum_current_normal_chord_um=h*1e6,reference_spacing_estimate=aperture/height,
    effective_current_elements=r['effective_current_elements'],intersecting_cells=r['intersecting_cells'],damage_alpha0p5_width_um=band*1e6,
    positive_excess_normal_strain_90percent_span_um=None if r.get('positive_excess_normal_strain_90percent_span_m') is None else r['positive_excess_normal_strain_90percent_span_m']*1e6,
    cubic_geometric_factor_bounds_relative_to_primary=[(low/aperture)**3-1,(high/aperture)**3-1],
    cubic_factor_is_not_a_flow_prediction=True,physical_sides_accepted=False))
 base=Path('build/reference-model/localwell-qualified-preparations-normal-geometry-r3');csvpath=base.with_suffix('.csv');pdf=base.with_suffix('.pdf');png=base.with_suffix('.png')
 assert not csvpath.exists() and not pdf.exists() and not png.exists()
 with csvpath.open('x') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 labels=['Centre*','0.5 mm','0.1 mm'];x=np.arange(3);fig,axes=plt.subplots(1,3,figsize=(13.8,4.8))
 for level,offset,color,label in [(14,-.08,'#96744d','Intermediate 14'),(106,.08,'#205a85','Intermediate 106')]:
  values=[r for r in rows if r['level']==level];v=np.array([r['candidate_opening_um'] for r in values]);lo=np.array([r['fit_minimum_um'] for r in values]);hi=np.array([r['fit_maximum_um'] for r in values])
  axes[0].errorbar(x+offset,v,yerr=[v-lo,hi-v],fmt='o',capsize=3,color=color,label=label)
 axes[0].set_ylabel('Opening-fit candidate (µm)');axes[0].set_title('(a) Fit rule and mesh sensitivity');axes[0].legend(fontsize=8)
 fine=[r for r in rows if r['level']==106]
 axes[1].bar(x-.18,[r['reference_spacing_estimate'] for r in fine],.36,color='#b1b6ba',label='Using reference height')
 axes[1].bar(x+.18,[r['effective_current_elements'] for r in fine],.36,color='#205a85',label='Using current full chord')
 axes[1].axhline(8,color='#a14335',ls='--',lw=1.1,label='Eight-element target');axes[1].set_ylabel('Candidate opening / spacing');axes[1].set_title('(b) Finer preparation: actual spacing');axes[1].legend(fontsize=8)
 for i,r in enumerate(fine):axes[1].text(i+.18,r['effective_current_elements']+.2,f"{r['effective_current_elements']:.2f}",ha='center',fontsize=8)
 values=fine[1:];xp=np.arange(2)
 for shift,key,color,label in [(-.25,'candidate_opening_um','#205a85','Opening-fit candidate'),(0,'positive_excess_normal_strain_90percent_span_um','#5c8d68','90% excess-stretch span'),(.25,'damage_alpha0p5_width_um','#c3974c','Damage α = 0.5 width')]:
  axes[2].bar(xp+shift,[r[key] for r in values],.25,color=color,label=label)
 axes[2].set_xticks(xp,['0.5 mm','0.1 mm']);axes[2].set_ylabel('Current length (µm)');axes[2].set_title('(c) Distinct geometric widths');axes[2].legend(fontsize=8)
 axes[1].set_ylim(0,18);axes[2].set_ylim(0,180)
 for ax in axes[:2]:ax.set_xticks(x,labels)
 for ax in axes:ax.set_xlabel('Distance from geometric seed end');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
 fig.suptitle('Unloaded preparations: geometry diagnostics, not propagating-flow verification',fontsize=12)
 fig.text(.5,.025,'* Centre sampled through ±0.5 µm limits; offset-halving checked. Bars in (a) span fitting rules, not confidence intervals. Physical sides remain unverified.',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,.07,1,.93]);fig.savefig(pdf);fig.savefig(png,dpi=140);plt.close(fig)
 differences=[]
 for location in ['centre limit','3.5','3.9']:
  coarse,fine_row=[next(r for r in rows if r['location']==location and r['level']==level) for level in [14,106]]
  differences.append(dict(location=location,relative_opening_candidate_change=(fine_row['candidate_opening_um']-coarse['candidate_opening_um'])/fine_row['candidate_opening_um']))
 out=E/'localwell-qualified-preparations-normal-geometry-summary-r3.json';assert not out.exists()
 out.write_text(json.dumps(dict(diagnostic_completed=True,scope=__doc__,rows=rows,opening_candidate_changes=differences,
  original_binding_path_failure_repaired_by_exact_numerical_reproduction=True,
  central_paired_limits=b['central_limits'],physical_sides_accepted=False,
  approximately_eight_against_finer_verified=False,physical_opening_range_verified=False,
  flow_or_propagation_verified=False,manuscript_figure_added=False,
  artifacts=dict(csv=str(csvpath),pdf=str(pdf),png=str(png)),
  bindings={str(p):sha(p) for p in [Path(__file__),first,second,plan_path,cache,csvpath,pdf,png]}),indent=2)+'\n')
 print(out,flush=True);print(differences,flush=True)
if __name__=='__main__':main()
