"""Prepare the coarse mesh with the fine benchmark's exact accepted history.

Use the fine execution's application and physical input sections. Replace only
mesh, its own prepared field source and the time/iteration controls. A failed
step invalidates this comparison; no extra cutback step may be accepted.
"""
from pathlib import Path
import json,math,re
import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked,sha
from kgd_actual_mesh_metadata import measured_metadata,dependencies

E=Path('validation/evidence/reference-model')
B=Path('build/reference-model/wilson-landis')

def block(s,name):
    m=re.search(r'^\['+name+r'\]\n.*?^\[\]',s,re.M|re.S)
    assert m,name
    return m

def main():
    name='KGD-coarse-fine-history-through0p09002-r2'
    cases=['KGD-main-iteration80-accepted-step-r1','KGD-fine-maintained-accepted-through0p09502-r1']
    paths=[Path(__file__),*dependencies()];receipts=[];decks=[]
    for case in cases:
        rp=E/(case+'.json');r=checked(rp);assert r['exit_code']==0 and r['all_ranks_library_verified']
        ap=E/(case+'-constraint-audits-r3-execution.json');audit=checked(ap);assert audit['passed'] and audit['physical_tolerances_unchanged']
        for row in audit['stages']:
            gate=checked(row['receipt']);assert gate['passed'];paths.append(Path(row['receipt']))
        dp=Path(r['command'][r['command'].index('-i')+1]);decks.append(dp.read_text());receipts.append(r);paths += [rp,ap,dp]
    coarse,fine=receipts;p=dict(coarse['parameters']);q=fine['parameters']
    for key in ['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','radius','opening_scale','time_scale','core_half_width','core_height','cutoff_stretch','printed_trace','apparent_viscosity_geometry']:
        assert p[key]==q[key],key
    assert p['spacing']>q['spacing'] and p['beta_s']==0
    fields=B/(cases[1]+'.e');paths.append(fields)
    with Dataset(fields) as f:times=np.asarray(f['time_whole'][:],float)
    k=np.flatnonzero(abs(times/q['time_scale']-.09002)<1e-12);assert len(k)==1
    times=times[:int(k[0])+1];assert times[0]==0 and np.all(np.diff(times)>0)
    s=decks[1];m=block(s,'Mesh');s=s[:m.start()]+block(decks[0],'Mesh')[0]+s[m.end():]
    prep=B/(p['prepared_case']+'.e');assert sha(prep)==p['prepared_exodus_sha256'];paths.append(prep)
    m=re.search(r'^  \[prepared_fields\]\n.*?^  \[\]',s,re.M|re.S);assert m
    b,n=re.subn(r'^    mesh = .*$', '    mesh = '+str(prep.resolve()),m[0],flags=re.M);assert n==1
    s=s[:m.start()]+b+s[m.end():]
    # Initial modal coefficients belong to the same prepared state as displacement.
    def modal_ic(t):
        section=block(t,'ICs');local=re.search(r'^  \[amplitudes\]\n.*?^  \[\]',section[0],re.M|re.S)
        assert local and 'type = ScalarComponentIC' in local[0]
        return section.start()+local.start(),section.start()+local.end(),local[0]
    start,end,coarse_ic=modal_ic(decks[0]);start,end,old_fine_ic=modal_ic(s)
    assert coarse_ic!=old_fine_ic
    s=s[:start]+coarse_ic+s[end:]
    # Mesh and initial prepared data vary; every physical residual row remains identical.
    def physical(t):
        t=t.replace(block(t,'Mesh')[0],'[Mesh]\n[]')
        t=re.sub(r'^  \[prepared_fields\]\n.*?^  \[\]','  [prepared_fields]\n  []',t,flags=re.M|re.S)
        start,end,ic=modal_ic(t)
        t=t[:start]+'  [amplitudes]\n    type = ScalarComponentIC\n    variable = amplitudes\n    values = OWN_PREPARED_MODAL_VALUES\n  []'+t[end:]
        return t.replace(block(t,'Executioner')[0],'[Executioner]\n[]')
    assert physical(s)==physical(decks[1])
    m=re.search(r'^  \[TimeStepper\]\n.*?^  \[\]',s,re.M|re.S);assert m
    b="  [TimeStepper]\n    type = TimeSequenceStepper\n    time_sequence = '"+' '.join(repr(t) for t in times.tolist())+"'\n    use_last_t_for_end_time = true\n  []"
    s=s[:m.start()]+b+s[m.end():]
    updates={'end_time':repr(float(times[-1])),'timestep_tolerance':repr(max(1e-10,16*math.ulp(float(times[-1])))),'nl_max_its':'80'}
    for key,value in updates.items():s,n=re.subn(r'^  '+key+r' = .*$', '  '+key+' = '+value,s,flags=re.M);assert n==1,key
    assert physical(s)==physical(decks[1])
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/name;runtime.mkdir(exist_ok=False);deck=runtime/'flow.i';deck.write_text(s)
    # Fresh execution metadata must not inherit a predecessor's native recovery claims.
    for key in list(p):
        if key.startswith(('native_','adaptive_','source_specific_native')):p.pop(key)
    p.update(name=name,end=float(times[-1]),mpi_ranks=2,time_stepper='TimeSequenceStepper',prescribed_time_sequence=times.tolist(),expected_accepted_steps=len(times)-1,executioner_end_time=float(times[-1]),execution_wall_limit_seconds=14400,nonlinear_iteration_budget=80,native_recovery_used=False,prescribed_seed_lower_bound_explicit=True,prescribed_seed_bound_value=1.,compute_fraction_gradients=False,timestep_tolerance=float(updates['timestep_tolerance']))
    metadata=measured_metadata(p,prep)
    for key,value in metadata['parameters'].items():
        if key in p:assert p[key]==value,key
    p.update(metadata['parameters'])
    for path,digest in p['iteration_target_preparation_gates'].items():
        assert sha(path)==digest;gate=checked(path);assert gate['passed'];paths.append(Path(path))
    app=Path(fine['command'][fine['command'].index('--n-threads=1')-1]);library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library)==fine['library_sha256']
    paths += [deck,app,library]
    result=dict(scope=__doc__,input_only_verified=True,application_executed=False,source_execution=cases[1],coarse_prepared_source_execution=cases[0],history_source=cases[1],app=str(app),library_sha256=fine['library_sha256'],parameters=p,measured_mesh_metadata=metadata,deck=str(deck),physical_rows_identical_to_fine=True,own_prepared_state_retained=True,own_prepared_modal_initialization=True,previous_mixed_initialization_corrected=True,exact_time_history_required=True,full_KGD_agreement_verified=False,spatial_convergence_verified=False,bindings={str(path):sha(path) for path in paths})
    out=E/(name+'-input.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
