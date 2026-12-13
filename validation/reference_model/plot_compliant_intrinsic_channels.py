"""Labeled current-material fraction sweep and aggregate intrinsic shear work."""
from pathlib import Path
import csv
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    E = Path('validation/evidence/reference-model')
    stem = 'explicit-grain-intrinsic-channel-comparison-r1'
    out = E/(stem+'.json')
    pdf = Path('build/reference-model')/(stem+'.pdf')
    assert not out.exists() and not pdf.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths, suites, points, work = [Path(__file__)], {}, [], []
    for choice in ['zero','physical']:
        source = E/('explicit-'+choice+'-grain-intrinsic-channel-r1.json')
        suite = json.loads(source.read_text())
        assert suite['passed'] and len(suite['cases']) == 20
        assert suite['grain_compliance_choice'] == choice
        assert suite['library_sha256'] == 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
        for path,digest in suite['bindings'].items(): assert sha(path) == digest,path
        paths.append(source)
        suites[choice] = suite
        for case in suite['cases']:
            execution = json.loads(Path(case['execution_receipt']).read_text())
            assert execution['exit_code'] == 0 and execution['all_ranks_library_verified'] and execution['library_unchanged']
            for path,digest in execution['bindings'].items(): assert sha(path) == digest,path
            width = execution['parameters']['fixture_options'].get('width',1.)
            for phase,state in case['phases'].items():
                if case['case'] not in ['blend','variable_fraction_work']:
                    points.append(dict(choice=choice,case=case['case'],phase=phase,
                                       fraction=state['uniform_phase_fraction'],
                                       normalized_flux=12*(.2 if phase=='g' else 1.)*state['flux']/width**3))
            if case['case'] == 'variable_fraction_work':
                field = Path('build/reference-model')/('explicit-'+choice+'-grain-intrinsic-channel-r1')/(case['case']+'.csv')
                row = {k:float(v) for k,v in list(csv.DictReader(field.open()))[-1].items()}
                paths.append(field)
                for phase in ['w','g']:
                    v0,relative_right = (1.,1.1) if phase=='w' else (.7,.4)
                    boundary = row['tau_'+phase+'_right']*relative_right-row['tau_'+phase+'_left']*v0
                    fluid = row['bodypower_'+phase]+boundary
                    solid = .2*row['tau_integral_'+phase]
                    heat = row['heating_'+phase]
                    work.append(dict(choice=choice,phase=phase,fluid_body_and_boundary_power=fluid,
                                     solid_viscous_power=solid,heating=heat,
                                     balance=fluid+solid-heat))
    fig,axes = plt.subplots(1,2,figsize=(10.4,4.2))
    x = np.geomspace(5e-7,1.,200)
    axes[0].loglog(x,x,'k-',lw=1,label='slit law')
    colors = {'g':'#b64916','w':'#176ca4'}
    for choice,marker in [('zero','o'),('physical','x')]:
        for phase in ['g','w']:
            rows = [r for r in points if r['choice']==choice and r['phase']==phase]
            axes[0].loglog([r['fraction'] for r in rows],[r['normalized_flux'] for r in rows],
                           marker,linestyle='none',color=colors[phase],ms=5,
                           fillstyle='none',label=('gas' if phase=='g' else 'water')+', '+choice)
    axes[0].set(xlabel=r'Actual phase fraction $\phi_f$',ylabel=r'$12\mu_f Q_f/a^3$ (unit pressure gradient)',
                title='(a) Phase-weighted slit conductance')
    axes[0].legend(fontsize=7,loc='upper left')
    offsets = [-.23,0,.23]
    for j,(key,label,color) in enumerate([('fluid_body_and_boundary_power','fluid work','#4b84b6'),
                                        ('solid_viscous_power','solid work','#ce8b39'),
                                        ('heating','minus heating','#777777')]):
        rows = [next(r for r in work if r['choice']=='physical' and r['phase']==phase) for phase in ['w','g']]
        values = [r[key]/r['heating']*(-1 if key=='heating' else 1) for r in rows]
        axes[1].bar(np.arange(2)+offsets[j],values,width=.21,label=label,color=color)
    axes[1].axhline(0,color='k',lw=.7)
    axes[1].plot([0,1],[0,0],'kd',ms=4,label='sum')
    axes[1].set(xticks=[0,1],xticklabels=['water','gas'],ylabel='Power divided by phase heating',
                title='(b) Variable-fraction aggregate work')
    axes[1].legend(fontsize=7,loc='upper left')
    axes[1].text(.5,.02,'Physical compliance; zero gives the same normalized terms',
                 transform=axes[1].transAxes,ha='center',fontsize=7)
    fig.tight_layout()
    fig.savefig(pdf)
    plt.close(fig)
    all_phases = [s for suite in suites.values() for c in suite['cases'] for s in c['phases'].values()]
    result = dict(scope=__doc__,passed=True,cases=40,points=points,variable_fraction_work=work,
                  maximum_relative_flux_error=max(s['relative_flux_defect'] for s in all_phases),
                  maximum_absolute_weak_work_defect=max(s['weak_work_defect'] for s in all_phases),
                  maximum_phase_fraction_error=max(s['fraction_absolute_error'] for s in all_phases),
                  fixed_state_flow_only=True,pressure_saturation_transport_solved=False,
                  physical_opening_range_verified=False,propagation_verified=False,
                  artifact=str(pdf),artifact_sha256=sha(pdf),bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,result['maximum_relative_flux_error'],result['maximum_absolute_weak_work_defect'],flush=True)


if __name__ == '__main__':
    main()
