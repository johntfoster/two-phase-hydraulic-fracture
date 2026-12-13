"""Combine audited unit-load and qualified binary-load conductances.

The original stopped unit-load controller and failed audit stay unchanged.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--evidence-name',required=True)
    args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model')
    output=evidence/(args.evidence_name+'.json')
    artifact=Path('build/reference-model/wilson-landis')/(args.evidence_name+'.pdf')
    assert not output.exists() and not artifact.exists()
    state_path=Path('.agent-runtime/orientation-fullrange-v1-study-state.json')
    state=json.loads(state_path.read_text())
    plan_path=evidence/'orientation-fullrange-v1-staging.json'
    assert state['plan_sha256']==digest(plan_path)
    plan=json.loads(plan_path.read_text());planned={v['name']:v for v in plan['cases']}
    tail_plan_path=evidence/'orientation-binary-tail-v1-staging.json'
    tail_state_path=Path('.agent-runtime/orientation-binary-tail-v1-study-state.json')
    tail_plan=json.loads(tail_plan_path.read_text());tail_state=json.loads(tail_state_path.read_text())
    assert tail_state['plan_sha256']==digest(tail_plan_path)
    assert tail_state['status']=='completed_14_normalized_tail_cases'
    assert state['status']=='terminal_mass-work_gate_failure'
    assert state['completed']==tail_plan['original_accepted_cases'] and len(state['completed'])==64
    assert all(digest(p)==h for p,h in tail_plan['prerequisites'].items())
    tail={p['source_case']:p for p in tail_plan['cases']}
    assert len(tail)==14 and set(tail)==set(tail_state['completed'])
    completed=state['completed']+tail_state['completed']
    assert len(completed)==len(set(completed))==78 and set(completed)==set(planned)
    complete=True;live=False;birth=None
    for sp,expected_birth in [(state_path,'46047599'),(tail_state_path,'46971517')]:
        pid=json.loads(sp.read_text())['pid'];proc=Path('/proc')/str(pid)
        if proc.exists():
            stat=proc.joinpath('stat').read_text().split(') ',1)[1].split()
            assert stat[19]!=expected_birth or stat[0]=='Z', 'Completed controller is still live'
    homogeneity_path=evidence/'orientation-binary-tail-v1-k21-p2q1-homogeneity.json'
    homogeneity=json.loads(homogeneity_path.read_text())
    assert max(homogeneity['relative_field_errors'].values())<1e-8
    assert all(digest(p)==h for p,h in homogeneity['bindings'].items())
    source=Path('references/data/wilson-landis-published-curves/fig11-orientation-errors.csv')
    published=np.genfromtxt(source,delimiter=',',names=True)
    records=[];bindings={str(source):digest(source),str(plan_path):digest(plan_path)}
    bindings.update({str(p):digest(p) for p in [state_path,tail_plan_path,tail_state_path,homogeneity_path]})
    cohort=Path(plan['cohort'])
    assert digest(cohort/'manifest.json')==plan['cohort_manifest_sha256']
    manifest=json.loads((cohort/'manifest.json').read_text())
    assert all(digest(cohort/p)==h for p,h in manifest['files'].items())
    tail_cohort=Path(tail_plan['cohort'])
    assert digest(tail_cohort/'manifest.json')==tail_plan['cohort_manifest_sha256']
    tail_manifest=json.loads((tail_cohort/'manifest.json').read_text())
    assert all(digest(tail_cohort/p)==h for p,h in tail_manifest['files'].items())
    bindings.update({str(p):digest(p) for p in [cohort/'manifest.json',tail_cohort/'manifest.json']})
    for source_name in completed:
        p=planned[source_name]
        name=tail[source_name]['name'] if source_name in tail else source_name
        selected_manifest=tail_manifest if source_name in tail else manifest
        gradient=tail_plan['gradient'] if source_name in tail else 1.
        files=[evidence/(name+'.json'),evidence/(name+'-batched-mass-work.json'),
               evidence/(name+'-geometry.json'),Path('.agent-runtime')/(name+'-actual-loader.json')]
        run,audit,geometry,maps=[json.loads(p.read_text()) for p in files]
        parameters=run['parameters'];g=geometry['cases'][0]
        assert run['exit_code']==0 and run['library_unchanged_during_run']
        assert run['library_sha256']==plan['library_sha256']
        assert audit['receipt_sha256']==digest(files[0])
        assert audit['maximum_cell_mass_rate_defect']<3e-11 and audit['relative_energy_balance_defect']<1e-5
        assert audit['driver_sha256']==selected_manifest['files']['validation/reference_model/wilson_landis/verify_orientation_batched.py']
        assert len(maps)==1
        assert all(h==plan['library_sha256'] for m in maps.values() for h in m.get('libraries',m).values())
        assert abs(parameters.get('nominal_pressure_gradient',-1.))==gradient
        assert run['driver_sha256']==selected_manifest['files']['validation/reference_model/wilson_landis/orientation.py']
        if source_name in tail:
            assert parameters['scaled_nonlinear_absolute_tolerance']==gradient*1e-11
        assert parameters['printed_trace'] and not parameters.get('node_centered',False)
        assert parameters['opening']==p['opening'] and parameters['lattice_p']==p['p'] and parameters['lattice_q']==p['q']
        assert abs(g['volume_equivalent_band_opening']-p['opening'])<1e-11
        assert all(digest(p)==h for p,h in g['bindings'].items())
        base=Path('build/reference-model/wilson-landis/orientation')/name
        assert audit['exodus_sha256']==digest(base.with_suffix('.e'))
        runtime=Path('.agent-runtime/reference-model/wilson-landis/orientation')/name
        assert run['input_sha256']==digest(runtime.with_suffix('.i')) and run['mesh_sha256']==digest(runtime.with_suffix('.msh'))
        bindings.update({str(p):digest(p) for p in files})
        records.append(dict(case=name,source_case=source_name,angle=parameters['angle_degrees'],opening=p['opening'],
            actual_pressure_gradient_magnitude=gradient,actual_load_mean_reference_flow=run['mean_reference_flow'],
            flow=run['mean_reference_flow']/gradient,
            ideal_slit_flow=p['opening']**3/12,maximum_cell_mass_rate_defect=audit['maximum_cell_mass_rate_defect'],
            relative_energy_balance_defect=audit['relative_energy_balance_defect']))
    aligned={r['opening']:r['flow'] for r in records if abs(r['angle'])<1e-10}
    for r in records:
        if r['opening'] in aligned:
            r['orientation_change_percent']=100*(r['flow']/aligned[r['opening']]-1)
            if r['angle']:
                select=published[np.isclose(published['angle'],r['angle'],atol=.01,rtol=0)&np.isclose(published['aperture'],r['opening'],atol=1e-12,rtol=0)]
                assert len(select)<=1
                if len(select):
                    r['published_orientation_change_percent']=float(select[0]['error_percent'])
                    r['difference_percentage_points']=r['orientation_change_percent']-r['published_orientation_change_percent']
    fig,axes=plt.subplots(1,2,figsize=(11,5.1),layout='constrained')
    colors=['C0','C1','C2']
    for (p,q),color in zip([(1,0),(2,1),(1,1)],colors):
        angle=np.degrees(np.arctan2(q,p))
        rows=sorted([r for r in records if abs(r['angle']-angle)<.01],key=lambda r:r['opening'])
        if rows:
            axes[0].loglog([r['opening'] for r in rows],[r['flow'] for r in rows],'o-',color=color,label=f'EG {angle:.2f} degrees')
            if q:axes[1].semilogx([r['opening'] for r in rows],[r['orientation_change_percent'] for r in rows],'o-',color=color,label=f'EG {angle:.2f} degrees')
        if q:
            rows=published[np.isclose(published['angle'],angle,atol=.01,rtol=0)]
            axes[1].semilogx(rows['aperture'],rows['error_percent'],'x--',color=color,alpha=.7,label=f'Published {angle:.2f} degrees')
    x=np.geomspace(plan['cases'][0]['opening'],plan['cases'][-1]['opening'],200)
    axes[0].loglog(x,x**3/12,'k:',label='Ideal slit cubic reference')
    axes[0].set(title='(a) Audited finite-strip conductance',ylabel='Reference flow per unit pressure gradient')
    axes[1].set(title='(b) Relative to aligned flow at each opening',ylabel='Orientation change (%)')
    for ax in axes:
        ax.set(xlabel='Opening / source ell0',xlim=(x[0]/1.3,x[-1]*1.3))
        ax.grid(alpha=.2);ax.legend(fontsize=8)
    label='Full aperture range, 64 unit + 14 binary-load cases'
    fig.suptitle(f'Figure11 conductance counterpart: {label}')
    fig.supxlabel('Sole finite solid law; printed benchmark flow, centered EG pressure and Q2 displacement.\n'
        'Q / |pressure gradient|; original unit-load failure retained. Finite reservoirs and crack geometry remain unmatched.',fontsize=8)
    fig.savefig(artifact);plt.close(fig)
    differences=[r['difference_percentage_points'] for r in records if 'difference_percentage_points' in r]
    result=dict(scope='Complete aperture-range conductance with qualified binary-load recovery for fixed-geometry legacy incompressible-water flow only. Original unit-load failure is retained. Unmatched geometry/domain and missing convergence prevent source-reproduction claim',
        complete_fullrange=complete,controller_verified_live=live,controller_birth=birth,controller_state_snapshot=state,
        tail_controller_state_snapshot=tail_state,original_unit_cases=64,binary_normalized_cases=14,
        homogeneity_qualification=homogeneity,records=records,matched_published_markers=len(differences),
        RMS_difference_percentage_points=float(np.sqrt(np.mean(np.square(differences)))) if differences else None,
        maximum_absolute_difference_percentage_points=float(np.max(np.abs(differences))) if differences else None,
        bindings=bindings,artifact=str(artifact),artifact_sha256=digest(artifact),driver_sha256=digest(__file__))
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(artifact)


if __name__=='__main__':
    main()
