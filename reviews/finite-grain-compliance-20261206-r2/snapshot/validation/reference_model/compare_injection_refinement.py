"""Compare audited sealed-fracture histories with identical physical forcing."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from fracture_observables import read


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def start(p):return p['dt'] if p.get('source_start_time') is None else p['source_start_time']


def main():
    parser=argparse.ArgumentParser();parser.add_argument('cases',nargs='+');parser.add_argument('--name',required=True);args=parser.parse_args()
    assert len(args.cases)>=2
    evidence=Path('validation/evidence/reference-model');records=[];audits=[];runs=[]
    for name in args.cases:
        execution=evidence/(name+'.json');run=json.loads(execution.read_text());runs.append(run)
        path=evidence/(name+'-mass.json');audit=json.loads(path.read_text())['cases'][0]
        assert audit['case']==name and audit['execution_exit_code']==0
        assert audit['input_sha256']==run['input_sha256'] and audit['library_sha256']==run['library_sha256']
        assert max(audit['global_phase_mass_defects'].values())<2e-9
        assert max(audit['maximum_element_phase_mass_rate_defects'].values())<3e-8
        audits.append(dict(path=str(path),sha256=digest(path)))
        records.append(read(name))
    reference=records[0];p=reference['parameters']
    for record,run in zip(records[1:],runs[1:]):
        q=record['parameters']
        for key in ('gas','gas_source_fraction','rate','water_bulk','capillary_curvature','matched'):
            assert p[key]==q[key],(key,p[key],q[key])
        for key,default in (('well_half_width',0.),('point_trace','legacy_single_owner')):
            assert p.get(key,default)==q.get(key,default),key
        assert start(p)==start(q),'Changing the source switch changes the physical forcing'
        assert runs[0]['library_sha256']==run['library_sha256'],'Use an identical constitutive/operator library'
    end=min(r['history'][-1]['time'] for r in records)
    # Include both saved time grids. Linear interpolation is only a comparison
    # operation; it does not manufacture a refined solution.
    times=np.unique(np.concatenate([[r['time'] for r in record['history'] if r['time']<=end+1e-12] for record in records]))
    times=times[times<=end+1e-12]
    quantities=('inlet_water_pressure','mean_water_pressure','normal_displacement_probe','maximum_damage_growth')
    metrics=[]
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    for record in records:
        rows=record['history'];t=np.array([r['time'] for r in rows]);parameters=record['parameters']
        curves={key:np.interp(times,t,[r[key] for r in rows]) for key in quantities}
        if record is reference:baseline=curves
        changes={}
        for ax,key in zip(axes.flat,quantities):
            ax.plot(times,curves[key],label=f'n={parameters["cells"]}, dt={parameters["dt"]:g}')
            scale=max(float(np.max(abs(baseline[key]))),1e-30)
            changes[key]=dict(final_value=float(curves[key][-1]),reference_final=float(baseline[key][-1]),
                final_difference=float(curves[key][-1]-baseline[key][-1]),
                maximum_absolute_difference=float(np.max(abs(curves[key]-baseline[key]))),
                maximum_difference_over_reference_peak=float(np.max(abs(curves[key]-baseline[key]))/scale))
        metrics.append(dict(case=record['case'],differences=changes))
    titles=('(a) Source-weighted water pressure','(b) Mean water pressure','(c) Normal displacement at (3, 3.5)','(d) Maximum damage increase')
    for ax,title in zip(axes.flat,titles):ax.set(title=title,xlabel='Time');ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle(f'Sealed fracture refinement: initial Sg={p["gas"]:g}, source start={start(p):g}')
    fig.supxlabel('Same physical mass-rate history and operator library. Two resolutions measure sensitivity; they do not establish convergence.',fontsize=9)
    target=Path('build/reference-model')/(args.name+'.pdf');fig.savefig(target);plt.close(fig)
    result=dict(scope='Audited refinement sensitivity at matched physical forcing, restricted to the common completed interval; no convergence or Wilson–Landis figure agreement inferred',
        common_end_time=float(end),source_start_time=start(p),common_library_sha256=runs[0]['library_sha256'],
        audit_bindings=audits,cases=records,metrics=metrics,artifact=str(target),artifact_sha256=digest(target),
        observer_sha256=digest(Path('validation/reference_model/fracture_observables.py')),driver_sha256=digest(Path(__file__)))
    (evidence/(args.name+'.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(metrics,indent=2))


if __name__=='__main__':main()
