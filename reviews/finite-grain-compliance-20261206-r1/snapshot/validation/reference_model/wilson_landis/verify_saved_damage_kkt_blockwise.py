"""Block-aware saved-state reader for the independent common damage audit.

Only bulk pressure enrichment enters the damage potential. Other Exodus
variables may exist solely on the boundary multiplier block and have no eb1
array. Preserve the core's equations, state selection and acceptance gates.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from netCDF4 import Dataset, chartostring
import verify_saved_damage_kkt as core


def read_bulk(case, state=-1):
    receipt = Path('validation/evidence/reference-model')/(case+'.json')
    run = json.loads(receipt.read_text()); assert run['all_ranks_library_verified']
    for path, digest in run['bindings'].items(): assert core.sha(path) == digest, path
    field = Path('build/reference-model/wilson-landis')/(case+'.e')
    with Dataset(field) as f:
        assert f['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(f['connect1'][:],int)-1
        points = np.column_stack([f['coordx'][:],f['coordy'][:]])
        names = list(chartostring(f['name_nod_var'][:]))
        nod = {name:np.asarray(f[f'vals_nod_var{names.index(name)+1}'][state])
               for name in ['ux','uy','d','pw'] if name in names}
        cell = {}; names = list(chartostring(f['name_elem_var'][:])) if 'name_elem_var' in f.variables else []
        if 'pressure_cell' in names:
            key=f'vals_elem_var{names.index("pressure_cell")+1}eb1'
            assert key in f.variables
            cell['pressure_cell']=np.asarray(f[key][state])
            assert cell['pressure_cell'].shape == (len(conn),)
        time=float(f['time_whole'][state])
    return receipt,run,field,conn,points,nod,cell,time


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('case')
    parser.add_argument('--old-case');parser.add_argument('--old-state',type=int,default=-1)
    parser.add_argument('--zero-lower',action='store_true');parser.add_argument('--intentional-stop-proof')
    parser.add_argument('--name',required=True);args=parser.parse_args()
    out=Path('validation/evidence/reference-model')/(args.name+'.json');assert not out.exists()
    core.read=read_bulk
    result=core.audit(args.case,args.old_case,args.zero_lower,args.old_state,args.intentional_stop_proof)
    result['reader_scope']=__doc__;result['bindings'][str(Path(__file__))]=core.sha(__file__)
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,result['passed'],result['damage_KKT_divided_by_Gc'],result['common_scaled_inactive_damage_l2'],flush=True)
    assert result['passed'], 'Retain failed common nodal damage gate.'


if __name__=='__main__':main()
