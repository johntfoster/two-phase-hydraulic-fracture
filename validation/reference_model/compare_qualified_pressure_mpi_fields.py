"""Compare exact-input serial/MPI pressure controls after independent ledgers."""
from pathlib import Path
import argparse,json
import numpy as np
from compare_qualified_pressure_gauge_histories import fields,sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('serial');p.add_argument('mpi');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    runs=[];paths=[Path(__file__),Path('validation/reference_model/compare_qualified_pressure_gauge_histories.py')]
    for case in [a.serial,a.mpi]:
        rp=E/(case+'.json');r=json.loads(rp.read_text());assert r['exit_code']==0 and r['all_ranks_library_verified']
        ap=E/(case+'-audits-r1-execution.json');audit=json.loads(ap.read_text());assert audit['passed'] and len(audit['stages'])==8
        for row in audit['stages']:
            record=json.loads(Path(row['receipt']).read_text())
            assert record.get('passed',record.get('normal_cone_ledger_passed',False)) or row['label']=='mechanical'
            for q,h in record['bindings'].items():assert sha(q)==h,q
            paths.append(Path(row['receipt']))
        for d in [r,audit]:
            for q,h in d['bindings'].items():assert sha(q)==h,q
        runs.append(r);paths += [rp,ap]
    assert runs[0]['parameters']['mpi_ranks']==1 and runs[1]['parameters']['mpi_ranks']==2
    assert runs[0]['library_sha256']==runs[1]['library_sha256']
    decks=[Path(r['command'][r['command'].index('-i')+1]) for r in runs]
    assert decks[0].read_bytes()==decks[1].read_bytes();paths+=decks
    x,px=fields(a.serial);y,py=fields(a.mpi);paths += [px,py]
    for key in ['time','conn','points']:np.testing.assert_array_equal(x[key],y[key])
    differences={}
    for kind in ['nodal','cell','glob']:
        assert set(x[kind])==set(y[kind])
        for name in x[kind]:
            if kind=='glob' and name in ['nonlinear_iterations','linear_iterations']:continue
            differences[kind+'/'+name]=float(np.max(abs(x[kind][name]-y[kind][name])))
    maximum=max(differences.values());passed=maximum<5e-11
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,serial_case=a.serial,MPI_case=a.mpi,
        exact_input_bytes=True,both_histories_independently_audited=True,absolute_field_gate=5e-11,
        maximum_absolute_field_difference=maximum,differences=differences,
        physical_opening_or_propagation_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,maximum,passed,flush=True);assert passed


if __name__=='__main__':main()
