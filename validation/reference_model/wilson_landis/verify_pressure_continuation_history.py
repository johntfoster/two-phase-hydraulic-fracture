"""Check native continuation fields, irreversible damage and saved states."""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
from netCDF4 import Dataset,chartostring
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from circular_mesh import shape
from model import evaluate
from pressure_case_data import constitutive_data
from pressure_run_record import read_run


def fields(path,points):
    with Dataset(path) as e:
        xy = np.stack([e['coordx'][:],e['coordy'][:]],axis=-1)
        lookup = {tuple(np.round(v,10)):i for i,v in enumerate(xy)}
        order = [lookup[tuple(np.round(v,10))] for v in points]
        names = list(chartostring(e['name_nod_var'][:]))
        return np.asarray(e['time_whole'][:]),{name:np.asarray(e[f'vals_nod_var{names.index(name)+1}'][:])[:,order] for name in ['ux','uy','d','pw']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    parser.add_argument('--allow-failed-prefix', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.case+'.json');run, context = read_run(source, args.case, args.allow_failed_prefix)
    parent_path = E/(run['restart_source']+'.json');parent = json.loads(parent_path.read_text())
    assert parent['exit_code']==0 and parent['library_sha256']==run['library_sha256']
    p = run['parameters'];a,h,R = p['half_length'],p['spacing'],p['radius']
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name;out = E/(args.name+'.json')
    assert not runtime.exists() and not out.exists();runtime.mkdir(parents=True)
    mesh = runtime/'disk.msh'
    points,cells,_ = quarter_disk(mesh,a+4.,4.,R,round((a+4.)/h),round(4/h),24)
    assert sha(mesh)==next(v for k,v in run['bindings'].items() if k.endswith('/disk.msh'))
    base = Path('build/reference-model/wilson-landis')/args.case
    parent_base = base.with_name(run['restart_source'])
    times,nod = fields(base.with_suffix('.e'),points)
    parent_times,parent_nod = fields(parent_base.with_suffix('.e'),points)
    assert abs(times[0]-run['restart_time'])<1e-12 and abs(parent_times[-1]-run['restart_time'])<1e-12
    assert abs(times[-1]-p['end'])<1e-12 and len(times)>1
    initial_error = max(float(np.max(abs(nod[k][0]-parent_nod[k][-1]))) for k in nod)
    assert initial_error<2e-12,initial_error
    assert np.min(nod['d'])>=-1e-12 and np.max(nod['d'])<=1+1e-12
    decrease = float(np.min(np.diff(nod['d'],axis=0)))
    assert decrease>=-1e-12,decrease
    with base.with_suffix('.csv').open() as f:rows = list(csv.DictReader(f))
    with parent_base.with_suffix('.csv').open() as f:parent_row = list(csv.DictReader(f))[-1]
    modal_error = max(abs(float(rows[0]['modal_'+str(i)])-float(parent_row['modal_'+str(i)])) for i in range(1+2*p['modes']))
    assert modal_error<2e-12 and len(rows)==len(times)
    constitutive = constitutive_data(run);q,w = np.polynomial.legendre.leggauss(5)
    records = []
    for t,time_value in enumerate(times):
        pressure = p['pressure_rate']*max(time_value-1,0.)
        pressure_error = float(np.max(abs(nod['pw'][t]-pressure)));assert pressure_error<2e-14
        u = np.stack([nod['ux'][t],nod['uy'][t]],axis=-1)
        energy = volume = 0.;min_J = min_pore = float('inf')
        for ids in cells:
            xy = points[ids]
            for i,xi in enumerate(q):
                for j,eta in enumerate(q):
                    N,dN = shape(xi,eta);jac = xy.T@dN;inverse = np.linalg.inv(jac)
                    F = np.eye(3);F[:2,:2] += u[ids].T@dN@inverse
                    P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
                    dP = np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],[1+eta,1+xi],[-(1+eta),1-xi]])/4
                    damage = float(P@nod['d'][t,ids[:4]])
                    grad = np.zeros(3);grad[:2] = nod['d'][t,ids[:4]]@dP@inverse
                    state = evaluate(F,damage,grad,pressure,0.,constitutive)
                    J = float(np.linalg.det(F));weight = w[i]*w[j]*np.linalg.det(jac)
                    energy += weight*state['energy'];volume += weight*J
                    min_J = min(min_J,J);min_pore = min(min_pore,float(sum(state['fractions'])))
        energy_error = abs(energy-float(rows[t]['stored_energy']))/max(abs(energy),1e-20)
        volume_error = abs(volume-float(rows[t]['current_volume']))/volume
        assert energy_error<2e-9 and volume_error<2e-12 and min_J>0 and min_pore>0,(time_value,energy_error,volume_error,min_J,min_pore)
        records.append(dict(time=float(time_value),pressure=float(pressure),minimum_sampled_J=min_J,
            minimum_sampled_pore_fraction=min_pore,relative_energy_error=energy_error,relative_volume_error=volume_error))
    paths = [Path(__file__),source,parent_path,mesh,base.with_suffix('.e'),base.with_suffix('.csv'),parent_base.with_suffix('.e'),parent_base.with_suffix('.csv'),Path(__file__).parents[1]/'model.py']
    paths += [Path(__file__).with_name(n) for n in ['circular_fixed_crack.py','rectangular_circular_mesh.py','circular_mesh.py']]
    paths += [Path(__file__).with_name('pressure_run_record.py')]
    paths += [Path(__file__).with_name('pressure_case_data.py')]
    out.write_text(json.dumps(dict(scope=__doc__,case=args.case,passed=True,execution=context,records=records,
        restart_field_maximum_absolute_defect=initial_error,restart_modal_maximum_absolute_defect=modal_error,
        minimum_saved_damage_increment=decrease,maximum_saved_damage_increment=float(np.max(np.diff(nod['d'],axis=0))),
        interpretation='The previous accepted loaded state is retained exactly and remains the irreversible history. These are prescribed-pressure mechanical steps, not a fluid-mass solve.',
        limitations=['Short loading prefix only; no propagation threshold or source-figure agreement.',
                     'Damage monotonicity and state checks do not replace a loaded phase KKT or a complete transient source-work audit.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,initial_error,modal_error,decrease,flush=True)


if __name__=='__main__':
    main()
