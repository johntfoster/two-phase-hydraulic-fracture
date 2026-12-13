"""Labeled fixed-crack boundary, mesh and prescribed-load controls."""
from pathlib import Path
import argparse
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_fixed_crack import sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',required=True)
    args = p.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(args.name+'.json')
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not out.exists() and not artifact.exists()
    records, bindings = {}, {}
    cases = dict(m2='a5-h0p5-R30-m2',m4='a5-h0p5-R30-m4',m8='a5-h0p5-R30-m8',
                 radius='a5-h0p5-R60-m4',mesh='a5-h0p2-R30-m8',loading='a5-h0p5-R30-m4-farstrain')
    for name,case in cases.items():
        path = E/('circular-fixed-crack-'+case+'-audit-r1.json')
        record = json.loads(path.read_text())
        assert record['passed'] and all(sha(p)==h for p,h in record['bindings'].items())
        records[name] = record
        bindings[str(path)] = sha(path)
    value = lambda key: records[key]['opening_probe']
    changes = dict(mode2_to4=(value('m4')-value('m2'))/value('m2'),
                   mode4_to8=(value('m8')-value('m4'))/value('m4'),
                   radius30_to60=(value('radius')-value('m4'))/value('m4'),
                   spacing0p5_to0p2=(value('mesh')-value('m8'))/value('m8'),
                   zero_total_stress_to_zero_far_strain=(value('loading')-value('m4'))/value('m4'))
    fig,axes = plt.subplots(1,2,figsize=(11.5,5.4))
    fig.subplots_adjust(left=.17,right=.98,bottom=.3,wspace=.55)
    labels = ['Modes: 2 to 4','Modes: 4 to 8','Radius: 30 to 60','h: 0.5 to 0.2']
    keys = list(changes)[:4]
    for i,key in enumerate(keys):
        value_percent = abs(100*changes[key])
        axes[0].plot(max(value_percent,1e-9),i,'<' if value_percent<1e-9 else 'o',color='#347a9c')
    axes[0].set_yticks(range(4),labels=labels)
    axes[0].set_xscale('log')
    axes[0].set_xticks([1e-9,1e-6,1e-3,1,100])
    axes[0].minorticks_off()
    axes[0].set(xlabel='Absolute displacement-probe change (%)',title='(a) Boundary and mesh controls',xlim=(2e-10,100),ylim=(-.5,3.5))
    axes[0].grid(axis='x',alpha=.25)
    axes[1].bar(['Zero remote\ntotal stress','Zero far-field\nstrain'],[1.,value('loading')/value('m4')],color=['#347a9c','#b46c36'])
    axes[1].set(ylabel='Displacement probe / zero-stress value',title='(b) Explicit exterior loading choices',ylim=(0,1.12))
    axes[1].grid(axis='y',alpha=.25)
    fig.suptitle('Finite-material fixed-crack circular-boundary checks')
    fig.text(.5,.035,'Probe: u_y at (0, 2); a = 5, prescribed uniform pressure = 0.0001, fixed diffuse damage.\n'
             'B0 = 0.45 and initial solid fraction = 0.9 are verification data. No fluid-mass solve or crack growth.\n'
             'Radius changes the graded ring; mesh refinement changes circular geometry. This is a sensitivity study.\n'
             'Mode changes below 1e-9% are shown at the axis floor. Exterior loading is not identified as source data.\n'
             'No source-figure match is claimed.',
             ha='center',fontsize=8)
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = sha(__file__)
    out.write_text(json.dumps(dict(scope=__doc__,passed_primary_work_and_state_gates=True,
        probe='u_y(0,2)',probe_values={k:value(k) for k in records},relative_changes=changes,
        maximum_relative_virtual_work_defect=max(r['relative_virtual_work_defect'] for r in records.values()),
        minimum_sampled_pore_fraction=min(r['minimum_sampled_pore_fraction'] for r in records.values()),
        convergence_established=False,source_figure_adoption=False,
        limitations=['Damage is prescribed; this is not a propagation threshold.',
                     'Only one spatial refinement and one radius change; graded exterior geometry changes.',
                     'Uniform pressure, B0, solid fraction and remote total stress are explicit verification choices.'],
        bindings=bindings,artifact=str(artifact),artifact_sha256=sha(artifact)),indent=2)+'\n')
    print(out,json.dumps(changes),flush=True)


if __name__ == '__main__':
    main()
