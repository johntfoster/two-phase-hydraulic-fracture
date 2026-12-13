"""Compare all saved nodal, cell and scalar outputs of an exact-input MPI replay."""
from pathlib import Path
import argparse,csv,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring


def fields(path):
    with Dataset(path) as f:
        X=np.column_stack([f['coordx'][:],f['coordy'][:]]);conn=np.asarray(f['connect1'][:],int)-1
        centers=X[conn].mean(axis=1);nodes=np.lexsort((X[:,1],X[:,0]));cells=np.lexsort((centers[:,1],centers[:,0]))
        names=list(chartostring(f['name_nod_var'][:]));element=list(chartostring(f['name_elem_var'][:]))
        values={'node/'+n:np.asarray(f[f'vals_nod_var{i+1}'][:])[:,nodes] for i,n in enumerate(names)}
        values.update({'cell/'+n:np.asarray(f[f'vals_elem_var{i+1}eb1'][:])[:,cells] for i,n in enumerate(element)})
        return np.asarray(f['time_whole'][:]),X[nodes],centers[cells],values


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('serial');p.add_argument('parallel');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipts=[E/(case+'.json') for case in [a.serial,a.parallel]];metadata=[json.loads(p.read_text()) for p in receipts]
    assert all(d['exit_code']==0 for d in metadata) and metadata[1]['all_ranks_library_verified']
    assert metadata[0]['input_sha256']==metadata[1]['input_sha256'] and metadata[0]['library_sha256']==metadata[1]['library_sha256']
    bases=[Path('build/reference-model')/case for case in [a.serial,a.parallel]]
    pair=[fields(base.with_suffix('.e')) for base in bases]
    assert np.array_equal(pair[0][0],pair[1][0]) and np.array_equal(pair[0][1],pair[1][1]) and np.array_equal(pair[0][2],pair[1][2])
    assert set(pair[0][3])==set(pair[1][3]);errors={};passed=True
    for name,reference in pair[0][3].items():
        computed=pair[1][3][name];assert np.all(np.isfinite(reference)) and np.all(np.isfinite(computed))
        error=float(np.max(abs(reference-computed)));gate=1e-11+1e-9*float(np.max(abs(reference)))
        errors[name]=dict(maximum_absolute_difference=error,gate=gate,passed=error<gate);passed &= error<gate
    summaries=[list(csv.DictReader(base.with_suffix('.csv').open())) for base in bases]
    assert len(summaries[0])==len(summaries[1]);scalar={}
    for key in summaries[0][0]:
        reference=np.array([float(r[key]) for r in summaries[0]]);computed=np.array([float(r[key]) for r in summaries[1]])
        error=float(np.max(abs(reference-computed)));gate=1e-11+1e-9*float(np.max(abs(reference)))
        scalar[key]=dict(maximum_absolute_difference=error,gate=gate,passed=error<gate);passed &= error<gate
    paths=[Path(__file__),*receipts,*[base.with_suffix(s) for base in bases for s in ['.e','.csv']]]
    out.write_text(json.dumps(dict(passed=bool(passed),scope=__doc__,states=len(pair[0][0]),nodal_and_cell_errors=errors,scalar_errors=scalar,propagation_or_resolution_verified=False,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out,passed,max(e['maximum_absolute_difference'] for e in errors.values()));assert passed


if __name__=='__main__':main()
