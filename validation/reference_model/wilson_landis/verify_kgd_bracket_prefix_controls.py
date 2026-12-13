"""Exercise exact bracket-prefix comparison on actual saved EG fields."""
from pathlib import Path
import json,shutil,hashlib
import numpy as np
from netCDF4 import Dataset,chartostring
from verify_kgd_bracket_prefix import compare_prefix,sha


def main():
    E=Path('validation/evidence/reference-model')
    snapshot_path=E/'KGD-target25-lower-bracket-snapshot-r1.json';s=json.loads(snapshot_path.read_text())
    for p,h in s['bindings'].items():assert sha(p)==h
    prefix=next(Path(p) for p in s['bindings'] if Path(p).name==s['source_case']+'.e')
    source=Path('build/reference-model/wilson-landis')/(s['source_case']+'.e')
    root=Path('build/reference-model/wilson-landis/KGD-bracket-prefix-controls-r1');assert not root.exists();root.mkdir()
    reference=root/'reference.e';candidate=root/'candidate.e'
    digest=sha(source);shutil.copyfile(source,reference);assert sha(reference)==digest==sha(source)
    shutil.copyfile(prefix,candidate);assert sha(candidate)==sha(prefix)
    positive=compare_prefix(candidate,reference);assert positive['prefix_frames']<positive['complete_frames']
    with Dataset(candidate) as f:
        nn=chartostring(f['name_nod_var'][:]).tolist();en=chartostring(f['name_elem_var'][:]).tolist();gn=chartostring(f['name_glo_var'][:]).tolist()
        gas_pressure='vals_nod_var'+str(nn.index('pw')+1)
        pressure_cell='vals_elem_var'+str(en.index('pressure_cell')+1)+'eb1'
        boundary_index=en.index('normal_reaction_w')+1
        boundary=next(k for k in f.variables if k.startswith('vals_elem_var'+str(boundary_index)+'eb'))
        valid=np.argwhere(~np.ma.getmaskarray(f[boundary][:]));assert len(valid)
        bindex=tuple(int(x) for x in valid[-1])
        scalar=gn.index('amplitudes_0')
    probes=[('coordinates','coordx',(0,),False),('connectivity','connect1',(0,0),False),
        ('time','time_whole',(-1,),False),('continuous_pressure',gas_pressure,(-1,0),False),
        ('pressure_enrichment',pressure_cell,(-1,0),False),
        ('boundary_multiplier',boundary,bindex,False),('scalar_amplitude','vals_glo_var',(-1,scalar),False),
        ('activity_mask',pressure_cell,(-1,0),True)]
    records=[]
    for label,var,index,mask in probes:
        with Dataset(candidate,'a') as f:
            original=f[var][index].item();mutant=f[var].get_fill_value() if mask else original+1
            f[var][index]=mutant
        try:compare_prefix(candidate,reference)
        except AssertionError:rejected=True
        else:raise AssertionError('Undetected mutation: '+label)
        with Dataset(candidate,'a') as f:f[var][index]=original
        compare_prefix(candidate,reference)
        records.append(dict(label=label,variable=var,index=index,mutation_rejected=rejected,
            original_value=original,mutated_value=float(mutant),original_data_restored=True))
    paths=[Path(__file__),Path(__file__).with_name('verify_kgd_bracket_prefix.py'),snapshot_path,prefix,reference,candidate]
    out=E/'KGD-native-bracket-prefix-reader-controls-r1.json';assert not out.exists()
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,actual_prefix_positive_control=positive,
        rejected_mutations=records,original_snapshot_and_live_source_unmodified=True,
        source_reference_captured_byte_hash=digest,completed_source_physical_qualification_claimed=False,
        exact_native_replay_verified=False,full_KGD_agreement_verified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out)
if __name__=='__main__':main()
