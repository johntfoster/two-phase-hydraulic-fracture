"""Three-mesh fixed-profile displacement and finite-kinematics controls."""
from pathlib import Path
import argparse
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_fixed_crack import sha


def main():
    parser = argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    args = parser.parse_args();E = Path('validation/evidence/reference-model')
    out = E/(args.name+'.json');artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not out.exists() and not artifact.exists()
    cases = ['circular-fixed-crack-a5-h0p5-R30-m8','circular-fixed-crack-a5-h0p2-R30-m8','circular-fixed-crack-a5-h0p1-R30-m8-max80']
    records,bindings = [],{}
    for h,case in zip([.5,.2,.1],cases):
        ap,kp = E/(case+'-audit-r1.json'),E/(case+'-kinematics-r1.json')
        audit,kin = json.loads(ap.read_text()),json.loads(kp.read_text())
        assert audit['passed'] and audit['case']==kin['case']
        assert all(sha(p)==v for r in [audit,kin] for p,v in r['bindings'].items())
        records.append(dict(spacing=h,probe=audit['opening_probe'],maximum_displacement_gradient=kin['maximum_sampled_displacement_gradient_norm'],
                            relative_virtual_work_defect=audit['relative_virtual_work_defect'],minimum_sampled_pore=audit['minimum_sampled_pore_fraction']))
        for p in [ap,kp]:bindings[str(p)]=sha(p)
    changes=[(records[i]['probe']-records[i-1]['probe'])/records[i-1]['probe'] for i in [1,2]]
    fig,axes = plt.subplots(1,2,figsize=(10.5,5.2));fig.subplots_adjust(left=.1,right=.97,bottom=.29,wspace=.38)
    for ax,key,label,title in zip(axes,['probe','maximum_displacement_gradient'],['Displacement u_y(0, 2)','Maximum sampled displacement-gradient norm'],['(a) Displacement probe','(b) Local finite kinematics']):
        ax.plot([r['spacing'] for r in records],[r[key] for r in records],'o-')
        ax.set_xscale('log');ax.set_xticks([.1,.2,.5],labels=['0.1','0.2','0.5']);ax.minorticks_off();ax.invert_xaxis()
        ax.set(xlabel='Core spacing h',ylabel=label,title=title);ax.grid(alpha=.25)
    axes[0].ticklabel_format(axis='y',style='sci',scilimits=(0,0))
    fig.suptitle('Fixed diffuse crack: spatial sensitivity')
    fig.text(.5,.035,'Same finite material, a = 5, radius = 30, eight modes, uniform pressure = 0.0001.\n'
             'Damage is fixed to the exponential profile; no phase-mass solve or propagation threshold.\n'
             'The h = 0.1 run required more than 16 Newton iterations; only the iteration budget was increased.\n'
             'All three mechanical work/state audits pass. The probe still changes about 11% on the last refinement.',ha='center',fontsize=8)
    fig.savefig(artifact);plt.close(fig);bindings[str(Path(__file__))]=sha(__file__)
    out.write_text(json.dumps(dict(scope=__doc__,passed_work_and_state_gates=True,records=records,
        successive_relative_probe_changes=changes,spatial_convergence_established=False,
        source_figure_adoption=False,interpretation='Last refinement changes the probe substantially. These fixed-profile controls do not certify a growth calculation on any mesh.',
        bindings=bindings,artifact=str(artifact),artifact_sha256=sha(artifact)),indent=2)+'\n')
    print(out,changes,flush=True)


if __name__=='__main__':main()
