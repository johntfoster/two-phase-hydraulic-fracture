"""Check saved damage irreversibility and reject a wrong-toughness inventory."""
from pathlib import Path
import argparse
import hashlib
import json
import linecache
import numpy as np
from netCDF4 import Dataset,chartostring
from verify_configured_finite_well_transport import audit


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--evidence-name',required=True);args=parser.parse_args()
    E=Path('validation/evidence/reference-model')
    output=E/(args.evidence_name+'.json');assert not output.exists()
    source=E/'transient-growing-damage-solid-reduction-r2.json'
    data=json.loads(source.read_text());records=[];bindings={str(source):digest(source)}
    for case in data['cases']:
        path=Path('build/reference-model')/(case['case']+'.e')
        with Dataset(path) as f:
            nn=list(chartostring(f['name_nod_var'][:]))
            damage=np.asarray(f[f'vals_nod_var{nn.index("d")+1}'][:])
        minimum=float(np.min(np.diff(damage,axis=0)));bounds=[float(damage.min()),float(damage.max())]
        growth=float(np.max(damage[-1]-damage[0]))
        assert minimum>=-1e-12 and bounds[0]>=0 and bounds[1]<=1+1e-12 and growth>1e-7
        records.append(dict(case=case['case'],minimum_accepted_damage_increment=minimum,
            damage_bounds=bounds,maximum_damage_growth=growth))
        bindings[str(path)]=digest(path)
    name=data['cases'][0]['case']
    try:
        audit(name)
    except AssertionError as error:
        tb=error.__traceback__
        while tb.tb_next is not None:tb=tb.tb_next
        failure_file=tb.tb_frame.f_code.co_filename;failure_line=tb.tb_lineno
        defect=tb.tb_frame.f_locals.get('inventory_defect')
        assert defect is not None and defect>=2e-10
        negative=dict(case=name,rejected=True,wrong_reference_toughness=.0025,actual_toughness=.000025,
            failed_assertion=linecache.getline(failure_file,failure_line).strip(),
            independent_inventory_defect=float(defect),required_inventory_tolerance=2e-10,
            scope='Material-data mismatch in the independent reconstruction is rejected; no simulation was modified')
    else:raise AssertionError('Incorrect material reference passed')
    for p in [Path(__file__),Path('validation/reference_model/verify_configured_finite_well_transport.py')]:bindings[str(p)]=digest(p)
    output.write_text(json.dumps(dict(records=records,negative_control=negative,bindings=bindings),indent=2)+'\n')
    print(json.dumps(negative))


if __name__=='__main__':main()
