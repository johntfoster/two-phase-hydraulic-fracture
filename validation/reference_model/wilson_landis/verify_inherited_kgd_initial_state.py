"""Verify inherited hydraulic initialization through a qualified source history.

Match exact coordinates without interpolating fields. Keep displacements,
damage and every exterior mode; verify zero initial pressure and flux.
Require the complete inherited history and its prior initialization proof.
A cross-library source additionally requires its source-specific fresh native
readback. This check supplies no propagation or convergence evidence.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from verify_unused_gradient_coupled_parity import read
from verify_kgd_bracket_prefix import checked, compare_prefix

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    parser.add_argument('--source',required=True);parser.add_argument('--source-transfer-proof',required=True)
    parser.add_argument('--native-bridge');a=parser.parse_args()
    E=Path('validation/evidence/reference-model');receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());source=E/(run['parameters']['prepared_case']+'.json');prep=json.loads(source.read_text())
    for r in [run,prep]:
        assert r['exit_code']==0 and r['all_ranks_library_verified']
        for p,h in r['bindings'].items():assert sha(p)==h,p
    previous_path=E/(a.source+'.json');previous=checked(previous_path)
    previous_transfer_path=E/(a.source_transfer_proof+'.json');previous_transfer=checked(previous_transfer_path)
    assert previous['exit_code']==0 and previous['all_ranks_library_verified']
    assert previous_transfer['passed'] and previous_transfer['case']==a.source
    assert previous_transfer['prepared_case']==run['parameters']['prepared_case']==previous['parameters']['prepared_case']
    assert run['parameters']['native_recovery_from']==a.source
    bridge_path=None
    if run['library_sha256']!=previous['library_sha256']:
        assert a.native_bridge, 'Cross-library history requires a source-specific decoded native readback.'
        bridge_path=E/(a.native_bridge+'.json');bridge=checked(bridge_path)
        assert bridge['passed'] and bridge['application_executed'] and bridge['source_case']==a.source
        assert bridge['actual_decoded_state_required'] and bridge['copied_history_is_not_a_decoded_state_check']
        assert previous['library_sha256']=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
        assert run['library_sha256']=='cb6505b0ff7d14ca2996518c4870e46be9d4275824941f7e224341fa62e19844'
        variants=bridge['variants'];assert variants
        for variant in variants:
            assert variant['exit_code']==0 and variant['all_actual_rank_libraries_verified']
            decoded=variant['actual_decoded_final_state']
            assert decoded['physical_fields_and_scalars_exact'] and not decoded['copied_history_used_as_decoded_state']
            assert all(set(r['libraries'].values())=={run['library_sha256']} for r in variant['observed_ranks'].values())
    prefix=compare_prefix(Path('build/reference-model/wilson-landis')/(a.source+'.e'),
                          Path('build/reference-model/wilson-landis')/(a.case+'.e'))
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
    paths=[Path(__file__),Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),Path(__file__).with_name('verify_prepared_kgd_transfer.py'),Path(__file__).with_name('verify_kgd_bracket_prefix.py'),receipt,source,lf,rf,previous_path,previous_transfer_path]
    if bridge_path:paths.append(bridge_path)
    record=dict(scope=__doc__,case=a.case,prepared_case=run['parameters']['prepared_case'],passed=all(v['passed'] for v in metrics.values()),metrics=metrics,
        exact_coordinate_mapping=True,solution_values_interpolated=False,own_prepared_state_used=True,
        qualified_source=a.source,source_transfer_proof=str(previous_transfer_path),
        source_specific_native_bridge=str(bridge_path) if bridge_path else None,
        complete_inherited_prefix=prefix,original_numeric_field_gates_unchanged=True,
        same_library_only_checker_retained=True,
        propagation_or_spatial_convergence_verified=False,bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(record,indent=2)+'\n');print(out,record['passed'],flush=True);assert record['passed']

if __name__=='__main__':main()
