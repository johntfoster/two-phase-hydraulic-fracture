"""Compare native circular KGD continuation with uninterrupted physical fields.

This short replay checks stored-variable and material-history continuity. It
does not establish mesh/time convergence or a physical opening resolution range.
"""
from pathlib import Path
import argparse
import json

import numpy as np
from netCDF4 import Dataset

from verify_circular_kgd_mass import sha


def compare(left,left_frame,right,right_frame):
    differences={}
    with Dataset(left) as a, Dataset(right) as b:
        for name in ['coordx','coordy','connect1','connect2','elem_num_map']:
            assert np.array_equal(a[name][:],b[name][:]),name
        keys=[n for n in a.variables if n.startswith(('vals_nod_var','vals_elem_var','vals_glo_var'))]
        assert set(keys)=={n for n in b.variables if n.startswith(('vals_nod_var','vals_elem_var','vals_glo_var'))}
        for key in keys:
            x=a[key][left_frame];y=b[key][right_frame]
            assert np.array_equal(np.ma.getmaskarray(x),np.ma.getmaskarray(y)),key
            error=np.ma.max(abs(x-y))
            differences[key]=float(error) if not np.ma.is_masked(error) else 0.
    return differences


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--restart',required=True);p.add_argument('--fresh',required=True);p.add_argument('--name',required=True)
    a=p.parse_args();E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    native_path=E/(a.restart+'.json');fresh_path=E/(a.fresh+'.json')
    native=json.loads(native_path.read_text());fresh=json.loads(fresh_path.read_text())
    assert native['exit_code']==fresh['exit_code']==0
    parent_name=native['parameters']['restart_from'];parent_path=E/(parent_name+'.json');parent=json.loads(parent_path.read_text())
    assert sha(parent_path)==native['parameters']['parent_receipt_sha256']
    checkpoints=native['parameters']['native_checkpoint_sha256']
    assert all(sha(p)==h for p,h in checkpoints.items())
    base=Path('build/reference-model/wilson-landis')
    files=[base/(n+'.e') for n in [a.restart,a.fresh,parent_name]]
    initial=compare(files[0],0,files[2],-1)
    final=compare(files[0],-1,files[1],-1)
    assert float(native['history'][-1]['time'])==float(fresh['history'][-1]['time'])
    maximum=max(*initial.values(),*final.values())
    result=dict(scope=__doc__,passed=maximum<2e-11,native_case=a.restart,fresh_case=a.fresh,
        parent_case=parent_name,maximum_saved_field_defect=maximum,
        initial_field_differences=initial,final_field_differences=final,
        final_time=float(native['history'][-1]['time']),parent_checkpoint_unchanged=True,
        relative_volume_flux_pressure_enrichment_damage_and_boundary_reaction_included=True,
        propagation_or_item9_verified=False,
        bindings={str(p):sha(p) for p in [Path(__file__),native_path,fresh_path,parent_path,*files]})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,'maximum field difference',maximum)
    assert result['passed'],'Preserve failed restart comparison; do not relax the gate.'


if __name__=='__main__':main()
