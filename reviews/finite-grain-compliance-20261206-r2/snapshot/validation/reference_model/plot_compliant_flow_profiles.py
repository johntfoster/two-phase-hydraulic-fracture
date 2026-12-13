"""Physical-unit profiles and separately measured candidate-opening fluxes.

Export full sampling windows and candidate intervals without accepting them
as physical sides or a resolved slit. Preserve signed fluxes outside the
candidate interval and source-bound nondimensional profiles.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('profiles');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');source=E/(a.profiles+'.json');d=json.loads(source.read_text());assert d['grain_compliance_choice']=='physical'
    run_path=E/(d['case']+'.json');run=json.loads(run_path.read_text());p=run['parameters'];assert run['exit_code']==0
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for r in [d,run]:
        for path,digest in r['bindings'].items():assert sha(path)==digest,path
    units=p['unit_scales_SI'];L=units['length'];T=units['time'];R=units['density'];P=units['pressure'];V=L/T;Q=L*L/T
    base=Path('build/reference-model')/a.name;pdf=base.with_suffix('.pdf');table=base.with_suffix('.csv');out=E/(a.name+'.json')
    assert not any(path.exists() for path in [pdf,table,out])
    groups={}
    for row in d['records']:
        if row.get('profile'):groups.setdefault((row['time'],row['reference_station']),{})[row['interval_kind']]=row
    records=[];rows=[];maximum_conversion_error=0.
    plt.rcParams.update({'font.size':8,'axes.titlesize':9,'legend.fontsize':7})
    with PdfPages(pdf) as pages:
        for (time,station),group in groups.items():
            if not {'sampling_window','candidate_opening'}<=group.keys():continue
            interval=group['candidate_opening']['profile']['geometry']['opening_interval'];width=interval[1]-interval[0];assert width>0
            fig,axes=plt.subplots(2,2,figsize=(8,6),layout='constrained')
            for j,kind in enumerate(['sampling_window','candidate_opening']):
                profile=group[kind]['profile'];samples=profile['samples'];s=np.array([v['coordinate'] for v in samples]);axis=s*L*1e6 if j==0 else s/width
                solid=np.array([v['solid_velocity'] for v in samples])*V
                axes[j,0].plot(axis,solid*1e3,'k:',label='Solid')
                for i,phase in enumerate(d['phases']):
                    intrinsic=np.array([v['intrinsic_velocity'][i] for v in samples])*V
                    relative=np.array([v['relative_velocity'][i] for v in samples])*V
                    flux=np.array([v['relative_volume_flux'][i] for v in samples])*V
                    phi=np.array([v['phi'][i] for v in samples])
                    conversion=float(np.max(abs(flux-phi*(intrinsic-solid))))
                    maximum_conversion_error=max(maximum_conversion_error,conversion)
                    assert conversion<1e-12
                    axes[j,0].plot(axis,intrinsic*1e3,label=phase+' intrinsic')
                    axes[j,0].plot(axis,relative*1e3,'--',label=phase+' relative')
                    axes[j,1].plot(axis,flux*1e3,label=phase)
                    for k,v in enumerate(samples):
                        rows.append([time*T,station*L,kind,phase,v['cell'],v['coordinate']*L,v['coordinate']/width,
                                     v['weight']*L,phi[k],solid[k],intrinsic[k],relative[k],flux[k],
                                     v['absolute_volume_flux'][i]*V,v['absolute_mass_flux'][i]*R*V,
                                     v['pressure'][i]*P,v['intrinsic_velocity_normal_gradient'][i]/T,
                                     v['relative_velocity_normal_gradient'][i]/T,v['physical_shear_heating'][i]*P/T])
                xlabel='Current normal coordinate (micrometres)' if j==0 else 'Current coordinate / candidate opening'
                for k in range(2):axes[j,k].set_xlabel(xlabel)
                axes[j,0].set_ylabel('Along-crack velocity (mm/s)');axes[j,1].set_ylabel('Relative volume flux density (mm/s)')
            for ax,label in zip(axes.ravel(),['(a) Sampling-window velocities','(b) Sampling-window phase flux','(c) Candidate-interval velocities','(d) Candidate-interval phase flux']):
                ax.set_title(label);ax.grid(alpha=.2);ax.legend()
                low,high=ax.get_ylim();low=min(0.,low);high=max(0.,high);span=high-low
                ax.set_ylim(low-.03*span,high+.08*span)
                ax.ticklabel_format(axis='y',style='plain',useOffset=False)
            geometry=group['candidate_opening']['profile']['geometry']
            phase_label='Gas--water' if d['phases']==['g','w'] else 'Water'
            fig.suptitle(f'Physical-compliance {phase_label} profiles\nx = {station*L*1e3:.3f} mm, t = {time*T*1e3:.3f} ms; candidate opening {width*L*1e9:.2f} nm\nPhysical sides and opening resolution remain unverified',fontsize=10)
            pages.savefig(fig);plt.close(fig)
            full=group['sampling_window']['profile']['integrated'];candidate=group['candidate_opening']['profile']['integrated'];phase_records=[]
            for i,phase in enumerate(d['phases']):
                q=full['relative_volume_flux'][i]*Q;qc=candidate['relative_volume_flux'][i]*Q
                phase_records.append(dict(phase=phase,sampling_window_relative_volume_flux_m2_per_s=q,
                    candidate_interval_relative_volume_flux_m2_per_s=qc,outside_candidate_relative_volume_flux_m2_per_s=q-qc,
                    signed_outside_fraction=(q-qc)/q if q else None,
                    sampling_window_absolute_mass_flux_kg_per_m_s=full['absolute_mass_flux'][i]*R*Q))
            records.append(dict(time_s=time*T,reference_station_m=station*L,candidate_opening_m=width*L,
                actual_current_normal_spacing_maximum_m=geometry['current_spacing_maximum']*L,
                effective_current_elements=geometry['effective_current_elements'],phase_fluxes=phase_records,
                physical_sides_accepted=False,slit_conductance_verified=False))
    assert records
    with table.open('x') as stream:
        writer=csv.writer(stream);writer.writerow(['time_s','reference_station_m','interval_kind','phase','cell','current_normal_coordinate_m','coordinate_over_candidate_opening','quadrature_weight_m','phase_fraction','solid_velocity_m_per_s','intrinsic_velocity_m_per_s','relative_velocity_m_per_s','relative_volume_flux_density_m_per_s','absolute_volume_flux_density_m_per_s','absolute_mass_flux_density_kg_per_m2_s','pressure_Pa','intrinsic_normal_velocity_gradient_per_s','relative_normal_velocity_gradient_per_s','physical_shear_heating_W_per_m3']);writer.writerows(rows)
    paths=[Path(__file__),source,run_path,pdf,table]
    out.write_text(json.dumps(dict(scope=__doc__,case=d['case'],profiles=a.profiles,pdf=str(pdf),csv=str(table),
        unit_scales_SI=units,records=records,maximum_SI_flux_conversion_identity_error=maximum_conversion_error,
        opening_resolution_item9='outstanding',physical_viscosity_verified_opening_range=None,
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n');print(out,pdf,table)


if __name__=='__main__':main()
