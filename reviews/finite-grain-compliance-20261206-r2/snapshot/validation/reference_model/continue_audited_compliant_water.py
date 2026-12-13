"""Audited same-library native state continuation for physical water loading.

The source checkpoint must be terminal and fully bound. Mesh, fields and
material history come from it; essential data, physics and solver controls
remain in the source input. Only start/end times and output base change.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import mpi_case_runner


def restart_input(text, mesh, checkpoint, old_end, new_end, was_restart):
    text,n=re.subn(r'^\[Mesh\]\n.*?^\[\]\n',f'[Mesh]\n  file = {Path(mesh).resolve()}\n[]\n',text,flags=re.M|re.S);assert n==1
    text,n=re.subn(r'^\[ICs\]\n.*?^\[\]\n','',text,flags=re.M|re.S)
    assert n==(0 if was_restart else 1), 'Unexpected initial-condition blocks in restart source.'
    text=re.sub(r'^[ \t]+initial_condition[ \t]*=.*\n','',text,flags=re.M)
    text,n=re.subn(r'^  restart_file_base = .*\n','',text,flags=re.M);assert n==int(was_restart)
    text,n=re.subn(r'^  start_time = .*\n','',text,flags=re.M);assert n==int(was_restart)
    assert text.count('[Problem]\n')==1;text=text.replace('[Problem]\n',f'[Problem]\n  restart_file_base = {checkpoint}\n')
    assert text.count('[Executioner]\n')==1;text=text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {old_end:.17g}\n')
    text,n=re.subn(r'^  end_time = .*$',f'  end_time = {new_end:.17g}',text,flags=re.M);assert n==1
    return text


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--name',required=True);p.add_argument('--end',type=float,required=True)
    for gate in ['mass', 'admissibility', 'mechanical', 'fluid']:
        p.add_argument('--'+gate+'-gate', required=True)
    p.add_argument('--overlap-gate')
    p.add_argument('--input-only', action='store_true')
    a=p.parse_args()
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');r=json.loads(source.read_text());params=copy.deepcopy(r['parameters'])
    assert r['exit_code']==0 and r['all_ranks_library_verified'] and params['native_checkpoint_output']
    assert params['gas']==0., 'This continuation is qualified for single-water history.'
    assert params['grain_compliance_choice']=='physical' and params['beta_s']==1/params['material']['K_s']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path,digest in r['bindings'].items():assert sha(path)==digest,path
    gates = {}
    markers = dict(mass='global_phase_mass_defects', admissibility='every_saved_state',
                   mechanical='relative_work_gate', fluid='relative_chemical_mass_gate')
    for kind, marker in markers.items():
        gate_path = E/(getattr(a, kind+'_gate')+'.json')
        gate = json.loads(gate_path.read_text())
        assert gate['passed'] and gate['case'] == a.source, kind
        assert marker in gate, 'Wrong audit type: '+kind
        for path, digest in gate['bindings'].items(): assert sha(path) == digest, path
        gates[kind] = dict(receipt=str(gate_path), sha256=sha(gate_path))
    assert len({g['receipt'] for g in gates.values()}) == 4
    if 'checkpoint_prefix_source_case' in params and 'native_restart_from' not in params:
        assert a.overlap_gate, 'The first replay prefix requires its overlapping-field gate.'
        overlap_path = E/(a.overlap_gate+'.json')
        overlap = json.loads(overlap_path.read_text())
        assert overlap['passed'] and overlap['reference'] == a.source
        assert overlap['case'] == params['checkpoint_prefix_source_case']
        assert overlap['absolute_gate'] == 5e-11
        assert overlap['maximum_absolute_field_difference'] < 5e-11
        for path, digest in overlap['bindings'].items(): assert sha(path) == digest, path
        gates['overlap'] = dict(receipt=str(overlap_path), sha256=sha(overlap_path))
    app=Path(params['app']).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==r['library_sha256']
    base=Path('build/reference-model')/a.source;cpdir=Path(str(base)+'_cp')
    steps=sorted((int(q.name.split('-mesh')[0]),q) for q in cpdir.glob('*-mesh.cpa.gz'));assert steps
    step,mesh=steps[-1];checkpoint=Path(str(mesh).removesuffix('-mesh.cpa.gz')).resolve()
    old_end=float(r['history'][-1]['time']);assert a.end>old_end
    checkpoint_hashes={str(q):sha(q) for q in cpdir.rglob('*') if q.is_file()}
    original=Path('.agent-runtime/reference-model')/a.source/'flow.i';assert sha(original)==r['input_sha256'];text=original.read_text()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False)
    text=restart_input(text,mesh,checkpoint,old_end,a.end,'native_restart_from' in params)
    deck=runtime/'flow.i';deck.write_text(text)
    params.update(name=a.name,end=a.end,start_time=old_end,native_restart_from=a.source,native_restart_receipt_sha256=sha(source),native_checkpoint_base=str(checkpoint),native_checkpoint_files_sha256=checkpoint_hashes,native_restart_source=str(Path(__file__).resolve()),mpi_entrypoint_source=str(Path(__file__).resolve()),mpi_entrypoint_sha256=sha(__file__),native_restart_required_gates=gates)
    control = runtime/'input-control.json'
    control.write_text(json.dumps(dict(scope=__doc__, source=str(source),
        source_sha256=sha(source), source_input=str(original),
        source_input_sha256=sha(original), deck=str(deck), deck_sha256=sha(deck),
        checkpoint_files_sha256=checkpoint_hashes, parameters=params,
        nonlinear_solve_requested=not a.input_only), indent=2)+'\n')
    if a.input_only:
        print(control, flush=True)
        return
    mpi_case_runner.RANKS=params['mpi_ranks']
    mpi_case_runner.run(app,deck,Path('build/reference-model')/a.name,runtime,a.name,params)
    assert all(sha(q)==h for q,h in checkpoint_hashes.items())


if __name__=='__main__':main()
