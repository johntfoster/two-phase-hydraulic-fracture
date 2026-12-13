"""Preserve the actual upper native state of an archived running KGD bracket.

Keep the original bracket and producer unchanged. The archived full history
must end at that upper state. This is a preservation certificate; physical
history and native-field qualification remain mandatory.
"""
from pathlib import Path
import argparse
import json
import re
import shutil
import sys
import time
import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked,sha,compare_prefix
from snapshot_running_kgd_accepted_state_r2 import live
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',required=True);parser.add_argument('--name',required=True);parser.add_argument('--archive',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis')
    old_path=E/(args.snapshot+'.json');old=checked(old_path)
    assert old['snapshot_integrity_verified'] and old['crossing_available']
    owner=old['source_controller_verified_live'];assert live(owner) and sha(owner['script'])==owner['script_sha256']
    field=Path(old['archived_field']);root=Path('.agent-runtime/reference-model/wilson-landis')/old['source_case']
    frozen_root=field.parents[3]
    # The bracket binds the archived files by their full relative paths.
    lookup={Path(path).name:Path(path) for path in old['bindings'] if Path(path).name in ['flow.i','input-control.json']}
    assert set(lookup)=={'flow.i','input-control.json'}
    config_path=lookup['input-control.json'];config=json.loads(config_path.read_text());p=config['parameters']
    assert sha(lookup['flow.i'])==config['input_sha256']
    with Dataset(field) as f:times=np.asarray(f['time_whole'][:],float)
    upper=old['selected_state_index']+1;assert upper==len(times)-1 and times[upper]==old['upper_time']
    assert np.all(np.diff(times)>0)
    prefix=compare_prefix(field,B/(old['source_case']+'.e'))
    text=re.sub(r'\x1b\[[0-9;]*m','',(root/(old['source_case']+'.log')).read_text())
    blocks=[block for block in re.split(r'(?=^Time Step \d+,)',text,flags=re.M)
        if block.startswith('Time Step '+str(upper)+',') and 'Solve Converged!' in block]
    assert len(blocks)==1
    residual=re.findall(r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)',blocks[0],re.M)
    assert residual and float(residual[-1][1])<p['nl_abs_tol']
    ranks=[]
    for pid in descendants(owner['pid']):
        try:
            proc=Path('/proc',str(pid));stat=(proc/'stat').read_text().rsplit(')',1)[1].split()
            if stat[0] in ['Z','X']:continue
            libs={line.split()[-1] for line in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
            if not libs:continue
            rank=int(next(v.split(b'=',1)[1] for v in (proc/'environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
            assert {sha(path) for path in libs}=={old['source_library_sha256']}
            ranks.append(dict(pid=pid,birth_ticks=int(stat[19]),rank=rank,libraries={path:sha(path) for path in libs}))
        except (FileNotFoundError,StopIteration):continue
    assert len(ranks)==p['mpi_ranks'] and {r['rank'] for r in ranks}==set(range(p['mpi_ranks']))
    counter=f'{upper:04d}';native=B/(old['source_case']+'_cp')/counter
    groups=list(native.parent.glob(counter+'-*'))
    assert {group.name for group in groups}=={counter+'-mesh.cpa.gz',*[counter+f'-restart-{rank}.rd' for rank in range(p['mpi_ranks'])]}
    files=[file for group in groups for file in ([group] if group.is_file() else group.rglob('*')) if file.is_file()]
    assert files
    archive=Path(args.archive);output=E/(args.name+'.json');assert not archive.exists() and not output.exists()
    assert archive.is_relative_to(Path('.archive'));archive.mkdir()
    preserved=[dict(source=str(B/(old['source_case']+suffix)),archived=str(field.with_suffix(suffix)),sha256=sha(field.with_suffix(suffix))) for suffix in ['.e','.csv']]
    preserved += [dict(source=str(root/name),archived=str(path),sha256=sha(path)) for name,path in lookup.items()]
    for file in files:
        target=archive/file;target.parent.mkdir(parents=True,exist_ok=True);digest=sha(file);shutil.copy2(file,target);assert sha(target)==sha(file)==digest
        preserved.append(dict(source=str(file),archived=str(target),sha256=digest))
    witness=archive/'accepted-upper-step.log';witness.write_text(blocks[0])
    assert live(owner) and all(live(rank) for rank in ranks)
    paths=[Path(__file__),old_path,field,config_path,lookup['flow.i'],witness,*[Path(row['archived']) for row in preserved]]
    result=dict(scope=__doc__,snapshot_integrity_verified=True,source_case=old['source_case'],
        original_bracket=str(old_path),source_application_exit_code=None,producer_interrupted=False,
        source_MPI_processes_confirmed_live=ranks,nonlinear_convergence_witness=True,
        all_source_bytes_stable_during_snapshot=True,accepted_saved_states=len(times),
        accepted_physical_times=times.tolist(),accepted_normalized_endpoint=float(times[-1]/p['time_scale']),
        native_checkpoint_counter=counter,archived_native_checkpoint=str((archive/native).resolve()),
        archived_field=str(field),archived_input_control=str(config_path),input_config_kind='input-control',
        actual_Newton_updates=int(residual[-1][0]),final_projected_residual=float(residual[-1][1]),
        original_archived_prefix_exact_in_current_source=prefix,
        physical_history_qualified=False,exact_native_readback_still_required=True,
        full_physical_audits_still_required=True,full_KGD_agreement_verified=False,
        target_half_length=old['target_half_length'],actual_upper_half_length=old['upper_half_length'],
        preserved_files=preserved,observed_unix=time.time(),bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,len(times),counter)


if __name__=='__main__':main()
