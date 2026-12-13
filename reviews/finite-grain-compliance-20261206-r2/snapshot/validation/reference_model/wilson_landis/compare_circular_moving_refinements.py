"""Mesh/time controls for the moving finite-solid gas/water verification disk."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_mesh import shape


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def measure(case, balance_name, aggregate_name):
    E = Path('validation/evidence/reference-model'); paths = [E/(n+'.json') for n in [case,balance_name,aggregate_name]]
    run, balance, aggregate = [json.loads(p.read_text()) for p in paths]
    assert run['exit_code'] == 0 and balance['passed'] and aggregate['passed']
    assert run['parameters']['ranks'] == 1 and run['parameters']['end'] == .02
    for d in [run,balance,aggregate]: assert all(sha(p)==h for p,h in d['bindings'].items())
    base = Path('build/reference-model/wilson-landis')/case
    with Dataset(base.with_suffix('.e')) as e:
        xy = np.asarray(np.stack([e['coordx'][:], e['coordy'][:]],axis=-1))
        names = list(chartostring(e['name_nod_var'][:])); enames = list(chartostring(e['name_elem_var'][:]))
        ib = list(e['eb_prop1'][:]).index(1)+1; conn = np.asarray(e[f'connect{ib}'][:])-1
        p = np.asarray(e[f'vals_nod_var{names.index("pw")+1}'][:])
        s = np.asarray(e[f'vals_nod_var{names.index("sg")+1}'][:])
        pe = np.asarray(e[f'vals_elem_var{enames.index("pressure_cell")+1}eb{ib}'][:])
        se = np.asarray(e[f'vals_elem_var{enames.index("saturation_cell")+1}eb{ib}'][:])
        times = np.asarray(e['time_whole'][:])
    q,w = np.polynomial.legendre.leggauss(5); area = 0.; pw = np.zeros(len(times)); sg = np.zeros(len(times))
    for k,ids in enumerate(conn):
        for i,xi in enumerate(q):
            for j,eta in enumerate(q):
                N,dN = shape(xi,eta); determinant = np.linalg.det(xy[ids].T@dN); assert determinant > 0
                weight=w[i]*w[j]*determinant; area+=weight
                P=np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
                pw+=weight*(p[:,ids[:4]]@P+pe[:,k]);sg+=weight*(s[:,ids[:4]]@P+se[:,k])
    pw/=area;sg/=area
    with base.with_suffix('.csv').open() as f: rows=list(csv.DictReader(f))
    last=aggregate['records'][-1];first=aggregate['records'][0]
    record=dict(case=case,cells=len(conn),core_cells=run['parameters']['cells'],dt=run['parameters']['dt'],
        reference_area=area,relative_circle_area_error=(area/(np.pi*16**2/4)-1),
        mean_water_pressure_change=float(pw[-1]-pw[0]),mean_gas_saturation_change=float(sg[-1]-sg[0]),
        radial_mode0=float(rows[-1]['modal_0']),radial_mode2=float(rows[-1]['modal_1']),tangential_mode2=float(rows[-1]['modal_2']),
        stored_energy_change_per_area=(last['energy']-first['energy'])/area,
        reference_heating_per_area=(last['intrinsic_reference_heating']+last['Darcy_drag_heating'])/area,
        maximum_combined_energy_balance_defect=balance['maximum_combined_energy_balance_defect'],
        paired_omission_witness_reference=balance.get('paired_negative_control_reference'))
    return record,run['library_sha256'],{str(p):sha(p) for p in paths}


def trends(records):
    result={}
    for k in ['mean_water_pressure_change','radial_mode0','radial_mode2','tangential_mode2','stored_energy_change_per_area','reference_heating_per_area']:
        values=np.array([r[k] for r in records]);differences=np.diff(values)
        rate=float(np.log2(abs(differences[0]/differences[1]))) if np.all(differences!=0) else None
        result[k]=dict(values=values.tolist(),successive_differences=differences.tolist(),
            monotonic=bool(differences[0]*differences[1]>0),three_level_difference_ratio_order=rate,
            relative_coarse_to_finest_change=float((values[-1]-values[0])/values[0]),
            relative_middle_to_finest_change=float((values[-1]-values[1])/values[1]))
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);args=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(args.name+'.json');artifact=Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not out.exists() and not artifact.exists()
    specs=[('n2','circular-moving-gas-water-n2-r1','circular-moving-gas-water-n2-balance-r1','circular-moving-gas-water-n2-work-r3')]
    for label in ['n4','n8','n2-halfstep','n2-quarterstep']:
        base='circular-moving-gas-water-'+label
        specs.append((label,base+'-r1',base+('-balance-paired-r2' if label=='n8' else '-balance-r1'),base+'-work-r1'))
    records={};bindings={};libraries=set()
    for label,case,balance,aggregate in specs:
        records[label],library,b=measure(case,balance,aggregate);libraries.add(library);bindings.update(b)
    assert len(libraries)==1
    mesh=[records[k] for k in ['n2','n4','n8']];time=[records[k] for k in ['n2','n2-halfstep','n2-quarterstep']]
    fig,axes=plt.subplots(2,2,figsize=(10,8.5));fig.subplots_adjust(bottom=.22,hspace=.5,wspace=.3)
    for ax,seq,xkey,ykey,title,ylabel in [
        (axes[0,0],mesh,'core_cells','radial_mode2','(a) Mesh: nonuniform radial amplitude','Radial harmonic n=2 amplitude'),
        (axes[0,1],mesh,'core_cells','mean_water_pressure_change','(b) Mesh: mean pressure change','Mean water-pressure change'),
        (axes[1,0],time,'dt','radial_mode2','(c) Time: nonuniform radial amplitude','Radial harmonic n=2 amplitude'),
        (axes[1,1],time,'dt','mean_water_pressure_change','(d) Time: mean pressure change','Mean water-pressure change')]:
        values=np.array([r[ykey] for r in seq])
        if ykey=='mean_water_pressure_change':
            values=(values-values[-1])/abs(values[-1])*1e6
            ylabel='Difference from finest pressure change (ppm)'
        ax.plot([r[xkey] for r in seq],values,'o-');ax.set_title(title,fontsize=11)
        ax.set_xlabel('Core subdivisions per side' if xkey=='core_cells' else 'Time step');ax.set_ylabel(ylabel);ax.grid(alpha=.25)
        ax.ticklabel_format(axis='y',style='sci',scilimits=(0,0));ax.ticklabel_format(axis='x',style='plain')
    fig.suptitle('Moving finite A/B gas-water disk: mesh and time controls')
    fig.text(.5,.04,'Same finite law, four exterior modes, radius 16, fixed damage 0.35 and traction ramp through time 0.02.\n'
        'Mesh sequence has 20/80/320 curved cells; time sequence has 2/4/8 accepted advances on 20 cells.\n'
        'Circle geometry changes with mesh. Three-level differences are measured controls, not a proved asymptotic limit.\n'
        'Pressure panels show differences from the finest sampled pressure change in parts per million.\n'
        'The finest mesh uses the bound coarse-mesh omission witness; its positive residual gates are unchanged.\n'
        'This is a coupled verification load, not a Wilson-Landis fracture comparison.',ha='center',fontsize=8)
    fig.savefig(artifact);plt.close(fig)
    for p in [Path(__file__),Path(__file__).with_name('circular_mesh.py')]:bindings[str(p)]=sha(p)
    result=dict(scope=__doc__,records=records,mesh_trends=trends(mesh),time_trends=trends(time),library_sha256=libraries.pop(),
        interpretation='Differences from the finest sampled state are not exact errors; simultaneous curved-geometry refinement is recorded.',
        remaining=['Radius/mode/source-loading convergence.','Damage evolution and fracture-figure adoption.','Final independent scientific acceptance.'],
        bindings=bindings,artifact=str(artifact),artifact_sha256=sha(artifact))
    out.write_text(json.dumps(result,indent=2)+'\n');print(out)
    for label in ['mesh_trends','time_trends']:print(label,result[label])


if __name__=='__main__':main()
