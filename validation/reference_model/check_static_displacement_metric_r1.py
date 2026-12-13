"""Independently check Q2 displacement and Q1 damage numerical metric integrals.

Prescribe the fields on a unit QUAD9 and compare the compiled merit increment
and saved time-kernel rows with exact tensor-product mass integrals. Central
energy differences check the new metric derivative; this is not equilibrium.
"""
from pathlib import Path
import argparse,csv,json,os,subprocess,time
import numpy as np
from netCDF4 import Dataset,chartostring
from mpi_case_runner import sha

def deck(field,amplitude):
    ax=amplitude if field=='ux' else 0.;ay=amplitude if field=='uy' else 0.;ad=amplitude if field=='d' else 0.
    parts=['''[Problem]
  type = FractureProblem
[]
[Mesh]
  [unit]
    type = GeneratedMeshGenerator
    dim = 2
    nx = 1
    ny = 1
    elem_type = QUAD9
  []
  [center]
    type = BoundingBoxNodeSetGenerator
    input = unit
    new_boundary = center
    bottom_left = '0.499999999 0.499999999 0'
    top_right = '0.500000001 0.500000001 0'
  []
[]
[Variables]
  [ux]
    order = SECOND
    scaling = 0.001
  []
  [uy]
    order = SECOND
    scaling = 0.001
  []
  [d]
    initial_condition = 0.2
    scaling = 0.001
  []
[]
[AuxVariables]
  [pw]
  []
  [sg]
  []
  [metric_ux]
    order = SECOND
  []
  [metric_uy]
    order = SECOND
  []
  [metric_d]
  []
[]
[Functions]
''']
    for name,expression in [('ux',f'{ax!r}*16*x*(1-x)*y*(1-y)*t/0.001'),('uy',f'{ay!r}*16*x*(1-x)*y*(1-y)*t/0.001'),('d',f'0.2+{ad!r}*(1-x)*(1-y)*t/0.001')]:parts.append(f'  [{name}]\n    type = ParsedFunction\n    expression = \'{expression}\'\n  []\n')
    parts.append('''[]
[Materials]
  [active]
    type = ADReferenceDamageEnergy
    displacements = 'ux uy'
    damage = d
    pressure_w = pw
    gas_saturation = sg
    G = 1
    K = 2.5
    K_s = 30000
    reference_fraction = 0.8
    reference_density = '2.6 0.0012 1'
    fluid_bulk = '0.1 2200'
    toughness = 0.01
    length = 0.1
    degradation_shape = 1.01
    beta_s = 0.000033333333333333335
    compute_fraction_gradients = false
  []
  [merit]
    type = ADStaticInitializationMerit
    damage = d
    rate_coefficient = 1
    displacements = 'ux uy'
    displacement_rate_coefficient = 100
  []
[]
[Kernels]
''')
    for name,component in [('ux',0),('uy',1)]:parts.append(f"  [force_{name}]\n    type = ADFractureMixtureMomentum\n    variable = {name}\n    component = {component}\n    include_inertia = false\n    fluid_phases = ''\n  []\n")
    parts.append('''  [damage]
    type = ADFractureWeakBalance
    variable = d
    rate_coefficient = 0
    local = fracture_damage_force
    gradient = fracture_microstress
  []
''')
    for name in ['ux','uy','d']:parts.append(f'  [metric_{name}]\n    type = CoefTimeDerivative\n    variable = {name}\n    Coefficient = {1 if name=="d" else 100}\n    save_in = metric_{name}\n  []\n')
    parts.append('[]\n[BCs]\n')
    for name in ['ux','uy','d']:
        for suffix,boundary in [('outer','left right top bottom')]+([('center','center')] if name!='d' else []):parts.append(f"  [{name}_{suffix}]\n    type = FunctionDirichletBC\n    variable = {name}\n    boundary = '{boundary}'\n    function = {name}\n  []\n")
    parts.append('[]\n[Postprocessors]\n')
    for name,prop in [('energy','fracture_reference_energy'),('merit','static_initialization_merit')]:parts.append(f"  [{name}]\n    type = ADElementIntegralMaterialProperty\n    mat_prop = {prop}\n    execute_on = 'INITIAL TIMESTEP_END'\n  []\n")
    parts.append('''[]
[Executioner]
  type = Transient
  scheme = implicit-euler
  dt = 0.001
  end_time = 0.001
  num_steps = 1
  solve_type = NEWTON
  automatic_scaling = false
  nl_abs_tol = 1e-14
  nl_rel_tol = 1e-13
  nl_max_its = 5
  petsc_options_iname = '-ksp_type -pc_type'
  petsc_options_value = 'preonly lu'
  [Quadrature]
    order = SEVENTH
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
''');return ''.join(parts)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build',required=True);p.add_argument('--name',required=True);p.add_argument('--cpu',type=int,required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');bp=Path(a.build);build=json.loads(bp.read_text());assert build['passed'];app=Path(build['app']);lib=app.parent/'lib/libfour_phase_fracture-opt.so.0';assert sha(lib)==build['library_sha256']
    folder=Path('.agent-runtime/reference-model')/a.name;out=E/(a.name+'.json');assert not out.exists() and not folder.exists();folder.mkdir();os.sched_setaffinity(0,{a.cpu});os.nice(10)
    paths=[Path(__file__),bp,lib,app];records=[];h=1e-6
    for field in ['ux','uy','d']:
        center=.002 if field=='d' else .0002;mass=1/9 if field=='d' else 64/225;coefficient=1 if field=='d' else 100
        for offset in [-h,0.,h]:
            amplitude=center+offset;case=field+('-minus' if offset<0 else '-plus' if offset>0 else '-center');d=folder/(case+'.i');d.write_text(deck(field,amplitude));base=folder/case;log=folder/(case+'.log');observed={}
            with log.open('x') as stream:
                child=subprocess.Popen(['/usr/bin/timeout','--kill-after=5','30',str(app),'--n-threads=1','-i',str(d),'Outputs/file_base='+str(base)],stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
                while child.poll() is None:
                    for proc in Path('/proc').iterdir():
                        if not proc.name.isdigit():continue
                        try:
                            stat=(proc/'stat').read_text().rsplit(')',1)[1].split()
                            if int(stat[1])!=child.pid and int(proc.name)!=child.pid:continue
                            loaded={r.split()[-1] for r in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in r}
                            if loaded:observed[int(proc.name)]={q:sha(q) for q in loaded}
                        except (OSError,ProcessLookupError):pass
                    time.sleep(.02)
            paths += [d,log];assert child.returncode==0,(case,child.returncode,log)
            assert observed and all(set(v.values())=={build['library_sha256']} for v in observed.values())
            rows=list(csv.DictReader(base.with_suffix('.csv').open()));assert len(rows)==2
            penalty=float(rows[-1]['merit'])-float(rows[-1]['energy']);expected=coefficient*amplitude*amplitude*mass/(2*.001)
            assert abs(penalty/expected-1)<1e-10,(field,penalty,expected)
            with Dataset(base.with_suffix('.e')) as f:
                names=list(chartostring(f['name_nod_var'][:]));x=np.asarray(f['coordx'][:]);y=np.asarray(f['coordy'][:]);r=np.asarray(f['vals_nod_var'+str(names.index('metric_'+field)+1)][-1]);nodes=np.flatnonzero((np.isin(x,[0,1])&np.isin(y,[0,1])) if field=='d' else np.ones(len(x),bool))
                if field=='d':expected_rows=coefficient*amplitude/.001*np.array([(1/3 if x[i]==0 else 1/6)*(1/3 if y[i]==0 else 1/6) for i in nodes]);selected=int(np.flatnonzero((x==0)&(y==0))[0])
                else:expected_rows=coefficient*amplitude/.001*np.array([(8/15 if x[i]==.5 else 1/15)*(8/15 if y[i]==.5 else 1/15) for i in nodes]);selected=int(np.flatnonzero((x==.5)&(y==.5))[0])
                error=float(np.max(abs(r[nodes]-expected_rows)));assert error/max(abs(expected_rows))<1e-10,(field,error,r[nodes],expected_rows)
                selected_row=float(r[selected])
            records.append(dict(field=field,offset=offset,amplitude=amplitude,penalty=penalty,exact_mass_integral=mass,expected_penalty=expected,maximum_row_error=error,selected_unscaled_metric_row=selected_row,observed_libraries=observed));paths += [base.with_suffix('.e'),base.with_suffix('.csv')]
    derivatives=[]
    for field in ['ux','uy','d']:
        rows=[r for r in records if r['field']==field];fd=(rows[2]['penalty']-rows[0]['penalty'])/(2*h);actual=rows[1]['selected_unscaled_metric_row'];error=abs(fd/actual-1);assert error<1e-8,(field,error)
        derivatives.append(dict(field=field,central_difference=fd,saved_kernel_row=actual,relative_error=error))
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,solved_prescribed_histories=9,metric_energy_relative_gate=1e-10,metric_row_relative_gate=1e-10,metric_derivative_relative_gate=1e-8,records=records,derivatives=derivatives,physical_equilibrium_verified=False,physical_opening_resolution_verified=False,bindings={str(q):sha(q) for q in paths}),indent=2)+'\n');print(out,flush=True)
if __name__=='__main__':main()
