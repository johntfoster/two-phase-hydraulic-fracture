"""Load independently verified preparation fields with the original input guard.

Restore only the recorded initial-guess declaration in the generated steady
preparation deck, so the original exact-input/library checks remain active.
The flow stage initializes new inventories from the new verified equilibrium;
no old-library inventory or native checkpoint is transferred.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import sys
import numpy as np
from netCDF4 import Dataset,chartostring

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_intrinsic_pressure_gradient_elided_preparation as entry
from prepared_external_static_guess import sections

STATIC_RENDER = workflow.render
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()


def restore_initial_declaration(parts, tail, source_text):
    """Require identical static inputs except for the initial-guess declaration."""
    assert set(parts['Variables']) == {'ux','uy','d'}
    assert not parts.get('UserObjects')
    old = sections(source_text)
    current = sections(STATIC_RENDER(parts,tail))
    for title in set(old)|set(current):
        if title not in ['ICs','UserObjects']:
            assert old.get(title,{}) == current.get(title,{}), ('Static preparation differs',title)
    assert set(old['UserObjects']) == {'initial_guess'}
    guess = old['UserObjects']['initial_guess']
    assert guess['type'] == 'SolutionUserObject' and guess['system_variables'].strip("'\"").split() == ['ux','uy','d']
    restored = copy.deepcopy(parts)
    restored['ICs'] = copy.deepcopy(old['ICs'])
    restored['UserObjects'] = copy.deepcopy(old['UserObjects'])
    assert STATIC_RENDER(restored,tail) == source_text, 'Original exact preparation input guard would fail.'
    return restored


def verified_source(case, gate):
    E = Path('validation/evidence/reference-model')
    receipt, proof = [E/(v+'.json') for v in [case,gate]]
    run, audit = [json.loads(path.read_text()) for path in [receipt,proof]]
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert run['parameters']['stage']=='mechanical_preparation'
    assert run['parameters']['material_interface']=='one_solid_s_g_w'
    assert audit['passed'] and audit['case']==case
    assert audit['damage_bounds_passed'] and audit['fixed_seed_error']==0
    # The independent force audit excludes essential displacement rows. Read
    # their actual saved values instead of assuming an unreported JSON key.
    field=Path('build/reference-model')/(case+'.e')
    assert run['bindings'][str(field)]==sha(field)
    with Dataset(field) as data:
        points=np.column_stack([np.asarray(data['coordx'][:]),np.asarray(data['coordy'][:])])
        assert np.allclose(points.min(axis=0),[0.,0.],atol=1e-12,rtol=0)
        assert np.allclose(points.max(axis=0),[6.,6.],atol=1e-12,rtol=0)
        boundary=np.any((abs(points)<1e-12)|(abs(points-6)<1e-12),axis=1)
        assert boundary.any()
        names=list(chartostring(data['name_nod_var'][:]))
        boundary_values=[]
        for variable in ['ux','uy']:
            values=data[f'vals_nod_var{names.index(variable)+1}'][-1]
            assert not np.any(np.ma.getmaskarray(values))
            boundary_values.append(np.asarray(values)[boundary])
    boundary_error=float(np.max(abs(np.asarray(boundary_values))))
    assert boundary_error==0.,('Nonzero essential displacement',boundary_error)
    for record in [run,audit]:
        for path,digest in record['bindings'].items():assert sha(path)==digest,path
    decks=[Path(p) for p in run['bindings'] if p.endswith('/prepare.i')]
    assert len(decks)==1 and sha(decks[0])==run['input_sha256']
    return run,decks[0].read_text(),dict(receipt=str(receipt),receipt_sha256=sha(receipt),
        equilibrium_gate=str(proof),equilibrium_gate_sha256=sha(proof),
        input=str(decks[0]),input_sha256=sha(decks[0]),
        boundary_field=str(field),boundary_field_sha256=sha(field),
        boundary_nodes=int(boundary.sum()),maximum_boundary_displacement=boundary_error)


def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument('--prepared-from',required=True)
    parser.add_argument('--app',required=True)
    parser.add_argument('--preparation-equilibrium-gate',required=True)
    args,remaining=parser.parse_known_args()
    assert '--prepare-only' not in remaining and '--preparation-initial-guess' not in remaining
    assert '--external-static-guess' not in remaining
    run,source_text,binding=verified_source(args.prepared_from,args.preparation_equilibrium_gate)
    old_render,old_run=workflow.render,mpi_case_runner.run
    restored=[]

    def render(parts,tail):
        if set(parts['Variables'])=={'ux','uy','d'}:
            parts=restore_initial_declaration(parts,tail,source_text)
            restored.append(True)
        return old_render(parts,tail)

    def execute(app,deck,base,runtime,name,parameters):
        assert restored and parameters['stage']=='coupled_loading'
        assert parameters['prepared_from']==args.prepared_from
        assert sha(Path(app).resolve().parent/'lib/libfour_phase_fracture-opt.so.0')==run['library_sha256']
        for key in ['receipt','equilibrium_gate','input','boundary_field']:
            assert sha(binding[key])==binding[key+'_sha256']
        manifest=runtime/'verified-static-field-transfer.json'
        manifest.write_text(json.dumps(dict(bindings=binding,
            exact_original_preparation_input_guard_preserved=True,
            same_library_guard_preserved=True,new_fluid_inventories=True,
            old_library_inventory_transferred=False,native_restart=False),indent=2)+'\n')
        return old_run(app,deck,base,runtime,name,dict(parameters,
            verified_static_equilibrium_gate=binding['equilibrium_gate'],
            verified_static_equilibrium_gate_sha256=binding['equilibrium_gate_sha256'],
            verified_static_field_manifest=str(manifest),
            verified_static_field_manifest_sha256=sha(manifest),
            verified_static_field_entrypoint=str(Path(__file__)),
            verified_static_field_entrypoint_sha256=sha(__file__)))

    workflow.render,mpi_case_runner.run=render,execute
    sys.argv=[sys.argv[0],*remaining,'--prepared-from',args.prepared_from,'--app',args.app]
    entry.main()


if __name__=='__main__':main()
