"""Freeze selected spatial states and complete named observables from a live WL run.

This diagnostic export preserves source indices and does not manufacture a
completed execution or consecutive history. The live source and intended
endpoint remain unchanged. Subsequent physics acceptance needs its own audits.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,sys,time
import numpy as np
from netCDF4 import Dataset,chartostring
from recover_named_observable_history import crosscheck


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(8*1024**2),b''):h.update(block)
    return h.hexdigest()


def witnesses(handle,app,library,ranks):
    proc=Path('/proc',str(handle['pid']));stat=proc.joinpath('stat').read_text().rsplit(')',1)[1].split()
    args=proc.joinpath('cmdline').read_bytes().rstrip(b'\0').split(b'\0')
    assert [v.decode() for v in args[1:]]==handle['command'][1:]
    assert stat[0] not in ['X','Z']
    parent=dict(pid=handle['pid'],birth_ticks=int(stat[19]))
    workers=[]
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            f=p.joinpath('stat').read_text().rsplit(')',1)[1].split()
            if int(f[1])!=handle['pid'] or f[0] in ['X','Z']:continue
            argv=p.joinpath('cmdline').read_bytes().split(b'\0')
            if not argv or argv[0].decode()!=str(app):continue
            env=p.joinpath('environ').read_bytes().split(b'\0')
            rank=int(next(v.split(b'=',1)[1] for v in env if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
            libs={line.split()[-1] for line in p.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in line}
            assert len(libs)==1 and sha(next(iter(libs)))==library
            workers.append(dict(pid=int(p.name),birth_ticks=int(f[19]),rank=rank,library_sha256=library))
        except (OSError,StopIteration):continue
    assert {w['rank'] for w in workers}==set(range(ranks))
    return dict(mpi=parent,workers=sorted(workers,key=lambda w:w['rank']))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('case');parser.add_argument('--name',required=True)
    parser.add_argument('--reconstructed-control',type=Path,
        help='Explicitly qualified reproduction of a legacy live input, not a fabricated execution receipt.')
    a=parser.parse_args()
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis');R=Path('.agent-runtime/reference-model/wilson-landis')
    out=E/(a.name+'.json');assert not out.exists()
    folder=B/a.name;folder.mkdir(exist_ok=False)
    runtime=R/a.case;control_path=a.reconstructed_control or runtime/'input-control.json';control=json.loads(control_path.read_text());p=control['parameters']
    if a.reconstructed_control:
        assert control['source_case']==a.case and control['exact_input_reconstruction_verified']
        assert control['only_reconstruction_difference']=='own generated mesh path; mesh bytes identical'
        for path,digest in control['bindings'].items():assert sha(path)==digest,path
    assert p['beta_s']==0 and p['water_bulk']==0 and p['printed_trace'] and p['material_interface']=='one_solid_s_g_w'
    assert p['apparent_viscosity_geometry']=='source_Q1_vertex_reconstruction'
    deck=runtime/'flow.i';assert sha(deck)==control['input_sha256']
    app=Path(p['app']).resolve();library_path=app.parent/'lib/libfour_phase_fracture-opt.so.0';library=sha(library_path)
    handle_path=runtime/('handle.json' if not a.reconstructed_control else a.case+'-handle.json')
    handle=json.loads(handle_path.read_text());before=witnesses(handle,app,library,p['mpi_ranks'])
    exodus=B/(a.case+'.e');raw_csv=B/(a.case+'.csv');original={str(q):sha(q) for q in [exodus,raw_csv]}
    with Dataset(exodus) as f:
        assert f['connect1'].elem_type=='QUAD9'
        times=np.asarray(f['time_whole'][:]);assert len(times)>2 and np.all(np.diff(times)>0)
        names=list(map(str,chartostring(f['name_glo_var'][:])));values=np.asarray(f['vals_glo_var'][:])
        assert np.isfinite(values).all() and not np.ma.getmaskarray(f['vals_glo_var'][:]).any()
        indices=sorted(set([0,len(times)-2,len(times)-1]))
        nodal_names=list(map(str,chartostring(f['name_nod_var'][:])));element_names=list(map(str,chartostring(f['name_elem_var'][:])))
        data=dict(points=np.column_stack([f['coordx'][:],f['coordy'][:]]),connectivity=np.asarray(f['connect1'][:],int)-1,
            selected_indices=np.array(indices,int),times=times[indices],all_times=times,global_names=np.array(names),global_values=values)
        for n in ['ux','uy','qx','qy','d','pw']:
            data['nodal_'+n]=np.asarray(f['vals_nod_var'+str(nodal_names.index(n)+1)][indices])
        for n in ['pressure_cell','water_mass_cell','cell_h']:
            data['cell_'+n]=np.asarray(f['vals_elem_var'+str(element_names.index(n)+1)+'eb1'][indices])
    csv_text=raw_csv.read_text();check=crosscheck(csv_text,times,names,values)
    assert all(sha(q)==h for q,h in original.items()),'Source changed during export; preserve attempt, capture again under a fresh name.'
    assert witnesses(handle,app,library,p['mpi_ranks'])==before
    for key,v in data.items():
        if key!='global_names':assert np.isfinite(v).all(),key
    packet=folder/'states.npz';np.savez_compressed(packet,**data)
    (folder/'source-input-control.json').write_bytes(control_path.read_bytes());(folder/'source-input.i').write_bytes(deck.read_bytes())
    (folder/'source-raw.csv').write_text(csv_text)
    table=folder/'named-observables.csv'
    with table.open('x') as stream:
        writer=csv.writer(stream);writer.writerow(['time','comparison_time','comparison_injected_volume','inlet_pressure_over_sigma0',*names])
        for t,row in zip(times,values):
            pin=row[names.index('pressure_continuous')]+row[names.index('pressure_enrichment')]
            writer.writerow([t,t/p['time_scale'],t*p['Q_full_per_unit_height']/p['opening_scale']/p['ell0']**2,pin/p['sigma0'],*row])
    paths=[Path(__file__),Path(__file__).with_name('recover_named_observable_history.py'),control_path,deck,library_path,*folder.iterdir()]
    result=dict(passed=True,scope=__doc__,source_case=a.case,parameters=p,source_running_at_capture=True,
        source_execution_complete=False,intended_source_end=p['end'],last_exported_time=float(times[-1]),
        selected_source_state_indices=indices,selected_times=times[indices].tolist(),complete_named_saved_states=len(times),
        selected_spatial_states_are_not_a_complete_time_history=True,source_full_file_hashes_at_capture=original,
        source_worker_witnesses_before_and_after=before,source_csv_check=check,
        source_sigma0_is_already_scaled=True,packet=str(packet),named_observable_table=str(table),
        physical_or_benchmark_acceptance=False,native_restart_qualified=False,source_worker_modified=False,
        reconstructed_input_control_used=bool(a.reconstructed_control),
        bindings={str(q):sha(q) for q in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['last_exported_time'],flush=True)


if __name__=='__main__':main()
