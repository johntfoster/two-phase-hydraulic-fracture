"""Verify an archived target bracket against its physically audited source.

Compare every Exodus variable and activity mask without interpolation. This
qualifies a saved prefix, not the selected native restart: a separate exact
zero-advance replay remains required before a target-refined advance.
"""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from netCDF4 import Dataset

E=Path('validation/evidence/reference-model')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checked(p):
    r=json.loads(Path(p).read_text())
    for q,h in r.get('bindings',{}).items():assert sha(q)==h,q
    return r


def compare_prefix(prefix,complete):
    counts=dict(variables=0,time_dependent_variables=0,static_variables=0)
    with Dataset(prefix) as a,Dataset(complete) as b:
        assert set(a.variables)==set(b.variables),'Variable inventory'
        assert set(a.dimensions)==set(b.dimensions),'Dimension inventory'
        time_dim=a['time_whole'].dimensions[0]
        assert b['time_whole'].dimensions==(time_dim,)
        count=len(a.dimensions[time_dim]);assert 0<count<=len(b.dimensions[time_dim])
        for key in a.dimensions:
            if key!=time_dim:assert len(a.dimensions[key])==len(b.dimensions[key]),key
        for key,v in a.variables.items():
            w=b[key];assert v.dimensions==w.dimensions and v.dtype==w.dtype,key
            selection=[slice(None)]*v.ndim
            if time_dim in v.dimensions:
                selection[v.dimensions.index(time_dim)]=slice(0,count)
                counts['time_dependent_variables']+=1
            else:counts['static_variables']+=1
            left=v[:];right=w[tuple(selection)] if selection else w[...]
            np.testing.assert_array_equal(np.ma.getmaskarray(left),np.ma.getmaskarray(right),err_msg=key+' mask')
            np.testing.assert_array_equal(np.ma.filled(left,0),np.ma.filled(right,0),err_msg=key+' value')
            counts['variables']+=1
        counts['prefix_frames']=count
        counts['complete_frames']=len(b.dimensions[time_dim])
    return counts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot',required=True);p.add_argument('--audit-summary',required=True)
    p.add_argument('--name',required=True);a=p.parse_args();out=E/(a.name+'.json');assert not out.exists()
    snapshot_path=E/(a.snapshot+'.json');snapshot=checked(snapshot_path)
    assert snapshot['snapshot_integrity_verified']
    if 'snapshot_manifest' in snapshot:
        assert sha(snapshot['snapshot_manifest'])==snapshot['snapshot_manifest_sha256']
    case=snapshot['source_case'];summary_path=E/(a.audit_summary+'.json');summary=checked(summary_path)
    assert summary['case']==case and summary['passed']
    assert summary.get('original_physical_gates_unchanged') or (summary.get('damage_constraint_work_accounted') and summary.get('physical_tolerances_unchanged'))
    stages={r['label']:r for r in summary['stages']}
    assert set(stages)=={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
    paths=[Path(__file__),snapshot_path,summary_path]
    for label,row in stages.items():
        gate=checked(row['receipt']);assert row['exit_code']==0 and gate['passed'] and gate['case']==case
        if label=='damage-history':assert gate['all_noninitial_saved_states_selected'] and gate['all_requested_states_audited']
        if label=='common-damage':assert gate['gates']['common_scaled_inactive_damage_l2']==1e-12
        if label=='mass':assert gate['scalar_precision_qualification']['passed'] and gate['original_mass_audit_bytecode_unchanged']
        if label=='work':assert gate['relative_work_gate']==2e-6
        if label=='admissibility':assert gate['raw_fields_used_without_clipping']
        paths.append(Path(row['receipt']))
    receipt=E/(case+'.json');run=checked(receipt)
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert run['library_sha256']==snapshot['source_library_sha256']
    assert run['parameters']['mpi_ranks']==snapshot['mpi_ranks']
    if 'archived_field' in snapshot:prefix=Path(snapshot['archived_field'])
    else:
        matches=[Path(q) for q in snapshot['bindings'] if Path(q).name==case+'.e']
        assert len(matches)==1;prefix=matches[0]
    complete=Path('build/reference-model/wilson-landis')/(case+'.e')
    counts=compare_prefix(prefix,complete)
    index=snapshot.get('selected_state_index',int(snapshot['checkpoint_step']))
    with Dataset(prefix) as f:
        time=float(f['time_whole'][index]);assert 0<index<len(f['time_whole'])
        expected=snapshot.get('lower_time',snapshot.get('saved_physical_time'))
        assert time==expected
    paths += [receipt,prefix,complete]
    result=dict(passed=True,scope=__doc__,case=case,snapshot=str(snapshot_path),
        selected_state_index=index,selected_time=time,counts=counts,
        all_archived_variables_and_masks_exact=True,all_archived_states_physically_audited=True,
        interpolation_used=False,source_history_completed=True,
        exact_native_replay_verified=False,full_KGD_agreement_verified=False,
        physical_opening_range_verified=False,bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)
if __name__=='__main__':main()
