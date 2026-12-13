"""Compare all saved circular KGD nodal, element-block and global MPI fields."""
from pathlib import Path
import argparse,csv,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring


def fields(path):
    with Dataset(path) as f:
        points=np.column_stack([f['coordx'][:],f['coordy'][:]])
        order=np.lexsort((points[:,1],points[:,0]));values={}
        names=list(chartostring(f['name_nod_var'][:]))
        for i,name in enumerate(names):values['nodal/'+name]=np.asarray(f[f'vals_nod_var{i+1}'][:])[:,order]
        geometry={}
        element_names=list(chartostring(f['name_elem_var'][:])) if 'name_elem_var' in f.variables else []
        blocks=sorted(name for name in f.variables if name.startswith('connect'))
        for block in blocks:
            index=block.removeprefix('connect');conn=np.asarray(f[block][:],int)-1
            center=points[conn].mean(axis=1);cell_order=np.lexsort((center[:,1],center[:,0]))
            geometry[block]=dict(type=f[block].elem_type,centers=center[cell_order])
            for i,name in enumerate(element_names):
                key=f'vals_elem_var{i+1}eb{index}'
                if key in f.variables:values['element/'+block+'/'+name]=np.asarray(f[key][:])[:,cell_order]
        if 'name_glo_var' in f.variables:
            for i,name in enumerate(chartostring(f['name_glo_var'][:])):
                values['global/'+str(name)]=np.asarray(f['vals_glo_var'][:])[:,i]
        return np.asarray(f['time_whole'][:]),points[order],geometry,values


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('serial');p.add_argument('parallel');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipts=[E/(case+'.json') for case in [a.serial,a.parallel]]
    metadata=[json.loads(path.read_text()) for path in receipts]
    assert all(r['exit_code']==0 for r in metadata) and metadata[1]['all_ranks_library_verified']
    original=next(path for path in metadata[0]['bindings'] if path.endswith('/flow.i'))
    assert metadata[0]['bindings'][original]==metadata[1]['input_sha256']
    assert metadata[0]['library_sha256']==metadata[1]['library_sha256']
    bases=[Path('build/reference-model/wilson-landis')/case for case in [a.serial,a.parallel]]
    lhs,rhs=[fields(base.with_suffix('.e')) for base in bases]
    assert np.array_equal(lhs[0],rhs[0]) and np.array_equal(lhs[1],rhs[1])
    assert set(lhs[2])==set(rhs[2]) and set(lhs[3])==set(rhs[3])
    for block in lhs[2]:
        assert lhs[2][block]['type']==rhs[2][block]['type']
        assert np.array_equal(lhs[2][block]['centers'],rhs[2][block]['centers'])
    errors={}
    def compare(name,reference,computed):
        assert reference.shape==computed.shape and np.all(np.isfinite(reference)) and np.all(np.isfinite(computed))
        error=float(np.max(abs(reference-computed)));gate=1e-11+1e-9*float(np.max(abs(reference)))
        errors[name]=dict(maximum_absolute_difference=error,gate=gate,passed=error<gate)
    for name,reference in lhs[3].items():compare(name,reference,rhs[3][name])
    summaries=[list(csv.DictReader(base.with_suffix('.csv').open())) for base in bases]
    assert len(summaries[0])==len(summaries[1]) and summaries[0][0].keys()==summaries[1][0].keys()
    for name in summaries[0][0]:
        compare('csv/'+name,*[np.array([float(row[name]) for row in summary]) for summary in summaries])
    paths=[Path(__file__),*receipts,*[base.with_suffix(s) for base in bases for s in ['.e','.csv']]]
    result=dict(passed=all(r['passed'] for r in errors.values()),scope=__doc__,states=len(lhs[0]),element_blocks=list(lhs[2]),
        comparison_errors=errors,propagation_or_figure_agreement_established=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'],len(errors))
    assert result['passed'],'Preserve failed MPI field comparison.'


if __name__=='__main__':main()
