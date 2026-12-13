"""Keep opening, actual normal spacing, damage width and localization separate.

Summarize matched saved diagnostics in SI units. Sampled velocity/heating
quantiles retain their quadrature limitation. This fixed-reference-station
summary does not establish own-tip matching, propagation or aperture conductance.
"""
from pathlib import Path
import argparse,csv,hashlib,json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from section_profiles import localization


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--analyses',nargs='+',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');table=Path('build/reference-model')/(a.name+'.csv');assert not out.exists() and not table.exists()
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest();paths=[Path(__file__),Path(__file__).parent/'wilson_landis/section_profiles.py'];records=[];matched={}
    def read(path):
        d=json.loads(path.read_text());paths.append(path)
        for f,h in d.get('bindings',{}).items():assert sha(f)==h,f
        return d
    for analysis in a.analyses:
        opening=read(E/(analysis+'-opening.json'));flow=read(E/(analysis+'-flow-profiles.json'));assert opening['case']==flow['case']
        run=read(E/(flow['case']+'.json'));params=run['parameters'];assert run['exit_code']==0 and flow['grain_compliance_choice']=='physical'
        assert params['beta_s']==1/params['material']['K_s'];units=params['unit_scales_SI'];L=units['length'];T=units['time'];V=L/T;Q=L*L/T
        for row in opening['records']:
            if 'primary_candidate' not in row or 'candidate_opening_current_geometry' not in row:continue
            key=(row['time']*T,row['reference_station']*L)
            imposed_mass=max(0.,row['time']-params['source_start_time'])*params['rate']*units['density']*L*L
            physical_input=(key[0],imposed_mass,params['material'])
            if key in matched:assert matched[key]==physical_input,'Compare the same time, injected mass and physical material.'
            else:matched[key]=physical_input
            entries=[r for r in flow['records'] if r['time']==row['time'] and r['reference_station']==row['reference_station']]
            full=next(r for r in entries if r.get('interval_kind')=='sampling_window')
            candidate=next(r for r in entries if r.get('interval_kind')=='candidate_opening')
            geometry=row['candidate_opening_current_geometry'];strain=row['excess_normal_strain_localization']
            band=next(b for b in row['damage_band_widths'] if b['damage_threshold']==.5)
            for i,phase in enumerate(flow['phases']):
                diagnostic=full['phase_diagnostics'][i];assert diagnostic['phase']==phase
                samples=full['profile']['samples'];rel=localization([v['coordinate'] for v in samples],[v['weight'] for v in samples],[v['cell'] for v in samples],[v['relative_velocity_normal_gradient'][i]**2 for v in samples])
                def span(d):
                    lo,hi=d['span_5_95'];return (hi-lo)*L
                q=full['profile']['integrated']['relative_volume_flux'][i]*Q;qc=candidate['profile']['integrated']['relative_volume_flux'][i]*Q
                record=dict(case=flow['case'],time_s=key[0],reference_station_m=key[1],injected_mass_kg_per_m=imposed_mass,phase=phase,
                    opening_candidate_m=row['primary_candidate']['opening']*L,actual_current_normal_chord_maximum_m=geometry['current_spacing_maximum']*L,effective_current_elements=geometry['effective_current_elements'],intersecting_element_count=geometry['intersecting_cells'],
                    damage_alpha0p5_width_m=band['current_width']*L if not band['ambiguous'] else None,
                    positive_excess_strain_span_5_95_m=span(strain),positive_excess_strain_90_percent_cells=len(strain['cells_carrying_90_percent']),signed_excess_strain_integral_m=strain['signed_integral']*L,negative_excess_strain_integral_m=strain['negative_integral']*L,
                    intrinsic_gradient_sampled_span_5_95_m=span(diagnostic['velocity_gradient_localization']),intrinsic_gradient_90_percent_cells=len(diagnostic['velocity_gradient_localization']['cells_carrying_90_percent']),
                    relative_gradient_sampled_span_5_95_m=span(rel),relative_gradient_90_percent_cells=len(rel['cells_carrying_90_percent']),
                    shear_heating_sampled_span_5_95_m=span(diagnostic['shear_heating_localization']),shear_heating_90_percent_cells=len(diagnostic['shear_heating_localization']['cells_carrying_90_percent']),
                    sampled_intrinsic_speed_maximum_m_per_s=max(abs(v['intrinsic_velocity'][i]) for v in samples)*V,
                    sampled_solid_speed_maximum_m_per_s=max(abs(v['solid_velocity']) for v in samples)*V,
                    wider_window_relative_volume_flux_m2_per_s=q,candidate_interval_relative_volume_flux_m2_per_s=qc,outside_candidate_relative_volume_flux_m2_per_s=q-qc,
                    localization_quadrature_order=full['profile']['quadrature_order'],velocity_heating_quantiles=diagnostic['velocity_gradient_localization']['quantile_convention'],strain_quantiles=strain['quantile_convention'],
                    fixed_reference_station=True,own_tip_matched=False,physical_walls_identified=False,slit_conductance_verified=False)
                records.append(record)
    assert records
    with table.open('x') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    paths.append(table)
    out.write_text(json.dumps(dict(scope=__doc__,records=records,CSV=str(table),physical_viscosity_verified_opening_range=None,item9_complete=False,localization_width_quadrature_convergence_verified=False,normal_refinement_isolated=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,table)
    for r in records:print(r['case'],r['reference_station_m'],'opening nm',r['opening_candidate_m']*1e9,'N_eff',r['effective_current_elements'],'strain um',r['positive_excess_strain_span_5_95_m']*1e6,'velocity-gradient um',r['intrinsic_gradient_sampled_span_5_95_m']*1e6,'heating um',r['shear_heating_sampled_span_5_95_m']*1e6)


if __name__=='__main__':main()
