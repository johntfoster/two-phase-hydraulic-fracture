"""Field/work homogeneity and unchanged audit gates for normalized loading."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset,chartostring


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def data(name):
    path=Path('build/reference-model/wilson-landis/orientation')/(name+'.e')
    with Dataset(path) as e:
        nod={str(n):np.asarray(e[f'vals_nod_var{i+1}'][-1]) for i,n in enumerate(chartostring(e['name_nod_var'][:]))}
        elem={str(n):np.asarray(e[f'vals_elem_var{i+1}eb1'][-1]) for i,n in enumerate(chartostring(e['name_elem_var'][:]))}
        glob=dict(zip(chartostring(e['name_glo_var'][:]),np.asarray(e['vals_glo_var'][-1])))
        return nod,elem,glob,np.asarray(e['connect1'][:]),path


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',default='orientation-load-scaling-r1');args=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(args.name+'.json');assert not out.exists()
    pairs=[('orientation-fullrange-v1-k20-p2q1','orientation-normalized-k20-p2q1-overlap-r1'),
           ('orientation-fullrange-v1-k21-p2q1','orientation-normalized-k21-p2q1-r1')]
    records=[];bindings={}
    for old,new in pairs:
        a,b=[json.loads((E/(n+'.json')).read_text()) for n in [old,new]]
        assert a['exit_code']==b['exit_code']==0 and a['library_sha256']==b['library_sha256']
        gradient=abs(b['parameters']['nominal_pressure_gradient']);assert gradient==1e-6
        for key in ['opening','spacing','half_width','repeat','length','lattice_p','lattice_q','pressure_penalty','printed_trace']:
            assert a['parameters'][key]==b['parameters'][key],key
        N,M,G,C,path=data(old);n,m,g,c,path2=data(new);assert np.array_equal(C,c)
        for field in ['zero','uy','d']:assert np.array_equal(N[field],n[field]),field
        errors={}
        for field in ['qx','qy','pw']:
            errors[field]=float(np.max(abs(n[field]/gradient-N[field]))/max(1.,np.max(abs(N[field]))))
        errors['pressure_cell']=float(np.max(abs(m['pressure_cell']/gradient-M['pressure_cell']))/max(1.,np.max(abs(M['pressure_cell']))))
        errors['heating']=float(abs(g['dissipation']/(gradient**2*G['dissipation'])-1))
        assert max(errors.values())<1e-8,errors
        audit_path=E/(new+'-batched-mass-work.json');audit=json.loads(audit_path.read_text())
        assert audit['receipt_sha256']==sha(E/(new+'.json')) and audit['exodus_sha256']==sha(path2)
        assert audit['maximum_cell_mass_rate_defect']<3e-11 and audit['relative_energy_balance_defect']<1e-5
        loader=Path('.agent-runtime')/(new+'-actual-loader.json');maps=json.loads(loader.read_text());assert len(maps)==1
        assert all(h==b['library_sha256'] for v in maps.values() for h in v['libraries'].values())
        conductance=b['mean_reference_flow']/gradient;relative=abs(conductance/a['mean_reference_flow']-1)
        assert relative<1e-8,relative
        records.append(dict(unit_case=old,normalized_case=new,relative_errors=errors,
            relative_conductance_difference=relative,normalized_conductance=conductance,
            actual_gradient=gradient,cell_mass_defect=audit['maximum_cell_mass_rate_defect'],
            relative_work_defect=audit['relative_energy_balance_defect'],
            unit_case_mass_status='Passed original audit' if 'k20' in old else 'Failed absolute cell audit; retained as numerical field reference only'))
        for p in [E/(old+'.json'),E/(new+'.json'),audit_path,loader,path,path2]:bindings[str(p)]=sha(p)
    scalar=E/'orientation-normalized-k21-p2q1-r1-mass-work.json';s=json.loads(scalar.read_text())
    b=json.loads((E/'orientation-normalized-k21-p2q1-r1-batched-mass-work.json').read_text())
    comparison={k:abs(s[k]-b[k])/max(1.,abs(s[k])) for k in s if isinstance(s[k],(int,float)) and k in b}
    assert max(comparison.values())<1e-11,comparison
    largest='orientation-normalized-k25-p2q1-guard-r1';run=json.loads((E/(largest+'.json')).read_text())
    check_path=E/(largest+'-batched-mass-work.json');check=json.loads(check_path.read_text())
    assert check['maximum_cell_mass_rate_defect']<3e-11 and check['relative_energy_balance_defect']<1e-5
    assert run['exit_code']==0 and run['parameters']['opening']==671.08864
    geometry=[]
    for n in [pairs[0][1],pairs[1][1],largest]:
        p=E/(n+'-geometry.json');d=json.loads(p.read_text());v=d['cases'][0]
        assert abs(v['volume_equivalent_band_opening']-v['nominal_far_opening'])<1e-11
        assert all(sha(p)==h for p,h in v['bindings'].items());geometry.append(str(p));bindings[str(p)]=sha(p)
    bindings[str(scalar)]=sha(scalar)
    for p in [E/(largest+'.json'),check_path,Path(__file__)]:bindings[str(p)]=sha(p)
    out.write_text(json.dumps(dict(scope='Exact fixed-state legacy-flow load homogeneity plus independent normalized-load mass/work/geometry gates. No change to old failed audit, tolerance, intrinsic closure or source geometry claim.',
        pairs=records,scalar_batch_relative_differences=comparison,largest_aperture_guard=largest,
        largest_cell_mass_defect=check['maximum_cell_mass_rate_defect'],largest_relative_work_defect=check['relative_energy_balance_defect'],
        geometry_receipts=geometry,bindings=bindings),indent=2)+'\n')
    print(out,flush=True)


if __name__=='__main__':main()
