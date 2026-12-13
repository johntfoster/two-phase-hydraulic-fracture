"""Compare two audited KGD methods on a shared accepted physical increment.

Retain the5e-11 full-field gate. Report permitted endpoint-clock roundoff and
interpolated Q1 output separately from independent preceding-state DOFs.
No solver promotion or isolated runtime conclusion follows from this check.
"""
from pathlib import Path
import argparse,json,math,re
import numpy as np
from compare_joint_startup_scales import section
from verify_unused_gradient_coupled_parity import read
from verify_kgd_bracket_prefix import checked,sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases',nargs=2,required=True);parser.add_argument('--native-readbacks',nargs=2,required=True)
    parser.add_argument('--older-volume',type=float,required=True);parser.add_argument('--parent-volume',type=float,required=True)
    parser.add_argument('--target-volume',type=float,required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model');paths=[Path(__file__)]
    runs=[];fields=[];decks=[];indices=[]
    for case,native_name in zip(args.cases,args.native_readbacks):
        rp=E/(case+'.json');run=checked(rp);assert run['exit_code']==0 and run['all_ranks_library_verified']
        assert run['parameters']['stage']=='coupled_loading' and run['parameters']['beta_s']==0
        suite_path=E/(case+'-constraint-audits-r3-execution.json');suite=checked(suite_path)
        assert suite['case']==case and suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages'])==6
        for row in suite['stages']:assert row['exit_code']==0 and checked(row['receipt'])['passed'];paths.append(Path(row['receipt']))
        npth=E/(native_name+'.json');native=checked(npth);assert native['case']==case and native['exact_native_replay_verified']
        f,field_path=read(case);assert sha(field_path)==run['bindings'][str(field_path)]
        p=run['parameters'];v=f['time']*p['Q_full_per_unit_height']/(p['opening_scale']*p['ell0']**2)
        ix=[]
        for target in [args.older_volume,args.parent_volume,args.target_volume]:
            selected=np.flatnonzero(abs(v-target)<1e-12);assert len(selected)==1,(case,target);ix.append(int(selected[0]))
        assert ix[2]==ix[1]+1 and ix[1]==ix[0]+1, 'No different accepted cutback schedule within the comparison interval.'
        deck=Path(run['command'][run['command'].index('-i')+1]);assert sha(deck)==run['input_sha256']
        fields.append(f);runs.append(run);decks.append(deck);indices.append(ix);paths += [rp,suite_path,npth,field_path,deck]
    assert runs[0]['library_sha256']==runs[1]['library_sha256']
    for title in ['Materials','Kernels','DGKernels','BCs','Bounds','ScalarKernels','DiracKernels','UserObjects','AuxKernels','Functions','Dampers']:
        assert section(decks[0].read_text(),title)==section(decks[1].read_text(),title),title
    x,y=fields;np.testing.assert_array_equal(x['points'],y['points'])
    assert set(x['conn'])==set(y['conn'])
    for key in x['conn']:np.testing.assert_array_equal(x['conn'][key],y['conn'][key])
    clock=[]
    for a,b in zip(indices[0],indices[1]):
        tx,ty=float(x['time'][a]),float(y['time'][b]);bound=max(16*math.ulp(max(1.,abs(tx),abs(ty))),*[run['parameters']['timestep_tolerance'] for run in runs])
        assert abs(tx-ty)<=bound;clock.append(dict(default_time=tx,candidate_time=ty,absolute_difference=abs(tx-ty),qualified_clock_bound=bound))
    scalars=[]
    for match in re.finditer(r'^  \[([^]]+)\]\n(.*?)^  \[\]\n',section(decks[0].read_text(),'Variables'),re.M|re.S):
        if 'family = SCALAR' in match[2]:scalars += [key for key in x['glob'] if key==match[1] or re.fullmatch(re.escape(match[1])+r'_\d+',key)]
    assert scalars and set(x['glob'])==set(y['glob'])
    corners=np.unique(x['conn']['connect1'][:,:4]-1)
    before=[]
    for position in [0,1]:
        a,b=indices[0][position],indices[1][position]
        for group in ['nodal','cell']:
            assert set(x[group])==set(y[group])
            for key in x[group]:
                xx,yy=x[group][key][a],y[group][key][b]
                if position==0 and group=='nodal' and key=='d':
                    np.testing.assert_array_equal(xx[corners],yy[corners])
                    differing=np.flatnonzero(xx!=yy);assert not len(np.intersect1d(differing,corners))
                    if len(differing):assert np.all(abs((xx[differing]-yy[differing])/np.spacing(yy[differing]))==1)
                else:np.testing.assert_array_equal(xx,yy,err_msg='preceding '+group+'/'+key)
        for key in scalars:assert x['glob'][key][a]==y['glob'][key][b]
        for key in x['masks']:np.testing.assert_array_equal(x['masks'][key][a],y['masks'][key][b])
        before.append(dict(source_state_position=position,independent_fields_and_scalars_exact=True))
    a,b=indices[0][-1],indices[1][-1];errors={}
    for group in ['nodal','cell']:
        for key in x[group]:errors[group+'/'+key]=float(np.max(abs(x[group][key][a]-y[group][key][b])))
    for key in scalars:errors['scalar/'+key]=float(abs(x['glob'][key][a]-y['glob'][key][b]))
    for key in x['masks']:np.testing.assert_array_equal(x['masks'][key][a],y['masks'][key][b])
    maximum=max(errors.values());gate=5e-11;passed=maximum<gate
    output=E/(args.name+'.json');assert not output.exists()
    result=dict(scope=__doc__,comparison_completed=True,passed=passed,strict_full_field_parity_passed=passed,
        cases=args.cases,older_volume=args.older_volume,parent_volume=args.parent_volume,target_volume=args.target_volume,
        maximum_absolute_solution_difference=maximum,absolute_solution_gate=gate,solution_differences=errors,
        preceding_states=before,time_comparisons=clock,endpoint_times_exact=all(row['absolute_difference']==0 for row in clock),
        physical_operator_sections_identical=True,all_six_physical_checks_and_exact_native_readbacks_passed=True,
        different_accepted_cutback_histories=False,postprocessor_differences={key:float(abs(x['glob'][key][a]-y['glob'][key][b])) for key in x['glob'] if key not in scalars},
        production_solver_promoted=False,isolated_runtime_speedup_established=False,full_KGD_agreement_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,passed,maximum,flush=True)
    assert passed,'Preserve the original strict field-identity failure.'
if __name__=='__main__':main()
