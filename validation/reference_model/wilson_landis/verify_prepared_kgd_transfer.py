"""Check fresh hydraulic initialization against its own prepared finite state.

Match exact coordinates without interpolating fields. Keep displacements,
damage and every exterior mode; verify zero initial pressure and flux.
This initialization check supplies no propagation or convergence evidence.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from verify_unused_gradient_coupled_parity import read

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());source=E/(run['parameters']['prepared_case']+'.json');prep=json.loads(source.read_text())
    for r in [run,prep]:
        assert r['exit_code']==0 and r['all_ranks_library_verified']
        for p,h in r['bindings'].items():assert sha(p)==h,p
    assert run['library_sha256']==prep['library_sha256']
    left,lf=read(run['parameters']['prepared_case']);right,rf=read(a.case)
    assert right['time'][0]==0
    lookup={tuple(p):i for i,p in enumerate(right['points'])};assert len(lookup)==len(right['points'])==len(left['points'])
    nodes=np.array([lookup[tuple(p)] for p in left['points']]);np.testing.assert_array_equal(left['points'],right['points'][nodes])
    metrics={}
    for key in ['ux','uy','d']:
        x=left['nodal'][key][-1];y=right['nodal'][key][0,nodes];error=float(np.max(abs(x-y)));scale=float(np.max(abs(x)))
        metrics[key]=dict(maximum_absolute_difference=error,reference_maximum=scale,relative_difference=None if scale==0 else error/scale,passed=error<=1e-25+1e-8*scale)
    for i in range(2*run['parameters']['modes']+1):
        key='modal_'+str(i);x=float(left['glob'][key][-1]);y=float(right['glob'][key][0]);error=abs(x-y)
        metrics[key]=dict(maximum_absolute_difference=error,reference_maximum=abs(x),passed=error<=1e-25+1e-8*abs(x))
    for key in ['qx','qy','pw']:
        maximum=float(np.max(abs(right['nodal'][key][0])));metrics['initial_'+key]=dict(maximum_absolute_value=maximum,passed=maximum==0)
    zero=float(np.max(abs(right['cell']['pressure_cell@eb1'][0])));metrics['initial_pressure_cell']=dict(maximum_absolute_value=zero,passed=zero==0)
    paths=[Path(__file__),Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),receipt,source,lf,rf]
    record=dict(scope=__doc__,case=a.case,prepared_case=run['parameters']['prepared_case'],passed=all(v['passed'] for v in metrics.values()),metrics=metrics,
        exact_coordinate_mapping=True,solution_values_interpolated=False,own_prepared_state_used=True,
        propagation_or_spatial_convergence_verified=False,bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(record,indent=2)+'\n');print(out,record['passed'],flush=True);assert record['passed']

if __name__=='__main__':main()
