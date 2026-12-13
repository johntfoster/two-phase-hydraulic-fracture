"""Replay qualified default, pressure-gradient and exterior-scalar inputs.

An isolated integration library must preserve each exact input's complete
saved fields. This is a fresh execution control, not native compatibility,
opening convergence or permission to replace a running library.
"""
from pathlib import Path
import argparse
import copy
import csv
import json
import os

import numpy as np
import mpi_case_runner
from netCDF4 import Dataset, chartostring

sha = mpi_case_runner.sha


def fields(path):
    with Dataset(path) as f:
        assert [key for key in f.variables if key.startswith('connect')] == ['connect1']
        X = np.column_stack([f['coordx'][:],f['coordy'][:]])
        connectivity = np.asarray(f['connect1'][:],int)-1
        centers = X[connectivity].mean(axis=1)
        nodes = np.lexsort((X[:,1],X[:,0]))
        cells = np.lexsort((centers[:,1],centers[:,0]))
        names = list(chartostring(f['name_nod_var'][:]))
        values = {'node/'+name:np.asarray(f[f'vals_nod_var{i+1}'][:])[:,nodes]
                  for i,name in enumerate(names)}
        if 'name_elem_var' in f.variables:
            names = list(chartostring(f['name_elem_var'][:]))
            values.update({'cell/'+name:np.asarray(f[f'vals_elem_var{i+1}eb1'][:])[:,cells]
                           for i,name in enumerate(names)})
        if 'name_glo_var' in f.variables:
            names = list(chartostring(f['name_glo_var'][:]))
            values.update({'global/'+name:np.asarray(f['vals_glo_var'][:])[:,i]
                           for i,name in enumerate(names)})
        return np.asarray(f['time_whole'][:]),X[nodes],centers[cells],values


def compare(source_base, replay_base):
    left, right = [fields(p.with_suffix('.e')) for p in [source_base, replay_base]]
    assert all(np.array_equal(a,b) for a,b in zip(left[:3],right[:3]))
    assert set(left[3]) == set(right[3])
    errors = {}
    for key,a in left[3].items():
        b = right[3][key]
        assert a.shape == b.shape and np.all(np.isfinite(a)) and np.all(np.isfinite(b))
        error = float(np.max(abs(a-b)))
        errors[key] = error
        assert error < 5e-11, (key,error)
    summaries = [list(csv.DictReader(p.with_suffix('.csv').open())) for p in [source_base,replay_base]]
    assert len(summaries[0]) == len(summaries[1]) and set(summaries[0][0]) == set(summaries[1][0])
    scalar = {}
    for key in summaries[0][0]:
        a,b = [np.array([float(row[key]) for row in rows]) for rows in summaries]
        error = float(np.max(abs(a-b)))
        assert np.all(np.isfinite(a)) and np.all(np.isfinite(b))
        scalar[key] = error
        assert error < 5e-11,(key,error)
    return dict(maximum_nodal_cell_difference=max(errors.values()),
                nodal_cell_differences=errors,scalar_differences=scalar,
                states=len(left[0]),absolute_gate=5e-11)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    cohort = Path('.agent-runtime/canonical-pressure-integration-r1')
    build_path = cohort/'build-result.json'
    build = json.loads(build_path.read_text())
    assert build['exit_code']==0 and build['external_framework_unchanged'] and build['canonical_source_unchanged']
    manifest_path = cohort/'source-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    app = Path(build['application'])
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==build['library_sha256']
    for rel,digest in manifest['candidate_bindings'].items():
        assert sha(app.parent/rel)==digest,rel
    # Preserve the canonical remote scalar feature as well as the new helpers.
    for rel in ['include/bcs/ADQuarterCircleExterior.h','src/bcs/ADQuarterCircleExterior.C']:
        assert manifest['candidate_bindings'][rel]==manifest['canonical_bindings'][rel]
    mpi_case_runner.RANKS = 1
    os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    records = []
    bindings = {str(p):sha(p) for p in [Path(__file__),build_path,manifest_path]}
    for label,source_case in [
        ('default','pressure-work-capillary-gas-water-n8-original-r1'),
        ('gradient','pressure-work-capillary-gas-water-n8-gradient-r1'),
        ('exterior-scalar','circular-scalar-pressure-compiled-controls-r2-new-scalar')]:
        source_path = E/(source_case+'.json')
        source = json.loads(source_path.read_text())
        assert source['exit_code']==0 and source['all_ranks_library_verified']
        for path,digest in source['bindings'].items():
            assert sha(path)==digest,path
        command = source['command']
        original = Path(command[command.index('-i')+1])
        assert sha(original)==source['input_sha256']
        base = Path(next(v.split('=',1)[1] for v in command if v.startswith('Outputs/file_base=')))
        name = args.name+'-'+label
        runtime = Path('.agent-runtime/reference-model')/name
        runtime.mkdir(exist_ok=False)
        deck = runtime/'replay.i'
        deck.write_bytes(original.read_bytes())
        assert 'recover' not in command
        parameters = copy.deepcopy(source['parameters'])
        parameters.update(name=name,app=str(app),integration_replay_source=source_case,
            integration_replay_source_sha256=sha(source_path),
            mpi_entrypoint_source=str(Path(__file__).resolve()),
            cross_library_native_restart=False,production_library_replaced=False)
        replay_base = Path('build/reference-model')/name
        replay = mpi_case_runner.run(app,deck,replay_base,runtime,name,parameters)
        assert replay['input_sha256']==source['input_sha256']
        result = compare(base,replay_base)
        records.append(dict(label=label,source=source_case,replay=name,passed=True,**result))
        for p in [source_path,E/(name+'.json'),original,base.with_suffix('.e'),base.with_suffix('.csv')]:
            bindings[str(p)] = sha(p)
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,
        fresh_independent_mass_and_work_audits_required=True,
        production_adoption_authorized=False,bindings=bindings),indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':
    main()
