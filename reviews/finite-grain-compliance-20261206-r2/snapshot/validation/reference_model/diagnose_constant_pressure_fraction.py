"""Quadrature/refinement diagnostic of the paired reversible fraction forces.

At identity deformation with no body force, uniform pressure and nonuniform
current fraction have exact stationary velocity zero. The original volume
weak form contains -p*(phi*test'+phi'*test), whose integral vanishes for a
homogeneous test. Independent FE assembly identifies any quadrature aliasing.
This is fixed-state phase momentum, not a mass/transport or solid solve.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from netCDF4 import Dataset,chartostring
from input_file import block,section
import mpi_case_runner


def independent(cells,points,variable):
    count=2*cells+1;A=lil_matrix((count,count));B=np.zeros(count)
    z,w=np.polynomial.legendre.leggauss(points);h=1/cells
    for e in range(cells):
        ids=[2*e,2*e+2,2*e+1]
        for s,weight in zip(z,w):
            N=np.array([s*(s-1)/2,s*(s+1)/2,1-s*s]);G=np.array([s-.5,s+.5,-2*s])*2/h
            x=e*h+(s+1)*h/2
            phi=.4+(.1*np.sin(2*np.pi*x) if variable else 0.)
            gradient=.2*np.pi*np.cos(2*np.pi*x) if variable else 0.
            local=weight*h/2*((4/3)*.6*phi*np.outer(G,G)+.4*phi*phi/.3*np.outer(N,N))
            force=-weight*h/2*(phi*G+gradient*N)
            for i,row in enumerate(ids):
                B[row]+=force[i]
                for j,col in enumerate(ids):A[row,col]+=local[i,j]
    result=np.zeros(count);result[1:-1]=spsolve(A.tocsr()[1:-1,1:-1],-B[1:-1])
    return np.linspace(0,1,count),result,float(np.linalg.norm(B[1:-1]))


def generate(path,cells,order,variable):
    phi='.4+.1*sin(2*pi*x)' if variable else '.4'
    gradient='.2*pi*cos(2*pi*x)' if variable else '0'
    functions={name:dict(type='ParsedFunction',expression="'"+expr+"'") for name,expr in [('phi',phi),('mass','1000*('+phi+')'),('gradphi',gradient)]}
    materials={
        'constants':dict(type='ADGenericConstantMaterial',prop_names="'fracture_J pressure fracture_drag_weight fracture_shear_weight'",prop_values="'1 1 .4 .6'"),
        'inverse':dict(type='ADGenericConstantRankTwoTensor',tensor_name='fracture_F_inverse',tensor_values="'1 0 0 0 1 0 0 0 1'"),
        'fractions':dict(type='ADGenericFunctionMaterial',prop_names="'fraction mass'",prop_values="'phi mass'"),
        'gradient':dict(type='ADGenericFunctionVectorMaterial',prop_names='fraction_gradient',prop_values="'gradphi 0 0'"),
        'flow':dict(type='ADFractureFluidBalance',phase='w',velocity='v',solid_velocity='zero',damage='zero',mass_property='mass',fraction_property='fraction',
            fraction_gradient_property='fraction_gradient',pressure_property='pressure',viscosity=1,permeability=.3,include_inertia='false')}
    text=f'[Mesh]\n  type = GeneratedMesh\n  dim = 1\n  nx = {cells}\n  elem_type = EDGE3\n[]\n'
    for title,entries in [('Variables',{'v':dict(order='SECOND')}),('AuxVariables',{'zero':dict(initial_condition=0)}),('Functions',functions),('Materials',materials),
        ('Kernels',{'momentum':dict(type='ADFractureWeakBalance',variable='v',local='fracture_momentum_local_w_0',gradient='fracture_momentum_gradient_w_0')}),
        ('DGKernels',{'fraction_face':dict(type='ADFracturePressureFractionFace',variable='v',component=0,pressure='pressure',fraction='fraction')}),
        ('BCs',{end:dict(type='DirichletBC',variable='v',boundary=end,value=0) for end in ['left','right']})]:
        text+=section(title,[block(name,values) for name,values in entries.items()])
    text+=f'''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-14
  nl_rel_tol = 1e-12
  nl_max_its = 4
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = {order}
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
'''
    path.write_text(text)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(parents=True,exist_ok=False)
    cases=[(8,'FIFTH',3,False)]+[(n,order,points,True) for order,points in [('FIFTH',3),('SEVENTH',4),('NINTH',5)] for n in [4,8,16,32]]
    mpi_case_runner.RANKS=1;records=[];paths=[Path(__file__),Path(mpi_case_runner.__file__)]
    for n,order,points,variable in cases:
        tag=f'n{n}-{order}-'+('variable' if variable else 'uniform');name=a.name+'-'+tag
        deck=runtime/(tag+'.i');generate(deck,n,order,variable);base=Path('build/reference-model')/name
        mpi_case_runner.run(Path(a.app).resolve(),deck,base,runtime,name,dict(stage='constant_pressure_fixed_state_momentum',cells=n,quadrature_order=order,
            variable_fraction=variable,pressure=1.,no_mass_or_solid_solve=True,mpi_entrypoint_source=str(Path(__file__).resolve())))
        with Dataset(base.with_suffix('.e')) as f:
            x=np.asarray(f['coordx'][:]);names=list(chartostring(f['name_nod_var'][:]))
            values=np.asarray(f[f'vals_nod_var{names.index("v")+1}'][-1]);index=np.argsort(x);x=x[index];values=values[index]
        rx,rv,residual=independent(n,points,variable);assert np.max(abs(x-rx))<1e-14
        disagreement=float(np.max(abs(values-rv)))
        records.append(dict(cells=n,order=order,variable_fraction=variable,maximum_velocity=float(np.max(abs(values))),
            independent_FE_maximum_velocity=float(np.max(abs(rv))),independent_zero_velocity_residual_norm=residual,
            maximum_compiled_vs_independent_FE_difference=disagreement,exact_zero_velocity_preserved=bool(np.all(values==0.)),execution_receipt=name))
        assert disagreement<2e-13,(tag,disagreement)
        paths += [deck,E/(name+'.json'),base.with_suffix('.e')]
        print(tag,records[-1]['maximum_velocity'],residual,disagreement,flush=True)
    assert records[0]['exact_zero_velocity_preserved']
    result=dict(scope=__doc__,measurement_completed=True,exact_constant_pressure_equilibrium_preserved=all(r['exact_zero_velocity_preserved'] for r in records),
        records=records,pressure_fraction_terms_changed=False,coupled_fracture_or_transport_verified=False,
        interpretation='Nonzero measured velocities are diagnostic errors relative to the exact zero-flow state, not accepted physical flow.',
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['exact_constant_pressure_equilibrium_preserved'])


if __name__=='__main__':main()
