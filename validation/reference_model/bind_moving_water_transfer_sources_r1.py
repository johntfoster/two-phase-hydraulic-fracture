"""Resolve actual transfer checkpoints without rewriting inherited run metadata.

Raw parameters retain source-history native qualification fields. These refer
to the predecessor, not the current transfer. The actual input and archived
checkpoint bytes control current provenance; fresh field/work gates control
qualification. No original execution is modified.
"""
from pathlib import Path
import json,re
from mpi_case_runner import sha


def main():
    E=Path('validation/evidence/reference-model');records=[];paths=[Path(__file__)]
    source=E/'localwell-n48-moving-water-native-to1-r1.json'
    for suffix,step,start in [('zero-readback',14,1.),('overlap',13,.95)]:
        case='localwell-moving-water-maintained-'+suffix+'-r1'
        ep=E/(case+'.json');run=json.loads(ep.read_text());assert run['exit_code']==0 and run['all_ranks_library_verified']
        for p,h in run['bindings'].items():assert sha(p)==h,p
        runtime=Path('.agent-runtime/reference-model')/case;deck=runtime/'flow.i';text=deck.read_text()
        base=re.findall(r'^  restart_file_base = (.+)$',text,re.M);assert len(base)==1
        base=Path(base[0]);assert base.name==f'{step:04d}'
        actual_start=float(re.findall(r'^  start_time = (.+)$',text,re.M)[0]);assert abs(actual_start-start)<1e-12
        native={str(p):sha(p) for group in base.parent.glob(base.name+'-*') for p in group.rglob('*') if p.is_file()};assert native
        records.append(dict(case=case,source_case='localwell-n48-moving-water-native-to1-r1',source_receipt=str(source),source_receipt_sha256=sha(source),
            actual_checkpoint_base=str(base),actual_checkpoint_source_step=step,actual_initial_time=actual_start,
            actual_checkpoint_files_sha256=native,source_library_sha256=run['source_library_sha256'],target_library_sha256=run['library_sha256'],
            inherited_native_parameter_fields_are_predecessor_provenance=True,
            qualification_requires_current_field_and_physical_ledger_receipts=True))
        paths += [ep,deck,source,*map(Path,native)]
    out=E/'moving-water-maintained-transfer-source-provenance-r1.json';assert not out.exists()
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,original_execution_records_changed=False,
        native_internal_history_qualified_by_this_binding=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
