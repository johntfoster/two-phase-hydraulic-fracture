"""Finite-material pressure patches with the parent-weighted loaded exterior.

Pressure and damage are prescribed. This verifies nonlinear mechanical
work, reference tangents and geometric refinement, not phase-mass transport
or hydraulic propagation. The finite constituent law is the sole material.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,sys,time
import numpy as np
from netCDF4 import Dataset,chartostring
from scipy.optimize import brentq
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block,section
from model import evaluate
from circular_mesh import quarter_disk,shape
from verify_circular_finite_solid import material
from exterior_phase_properties import from_reference_data
from verify_exterior_loaded_reference import stiffness,remote


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pressure_transform_P00(F,p,S,data):
    step=np.zeros((3,3));step[0,0]=1e-6
    return (evaluate(F+step,0.,np.zeros(3),p,S,data)['potential']-
            evaluate(F-step,0.,np.zeros(3),p,S,data)['potential'])/2e-6


def stable_energy(state,F,p,S,data):
    # Same finite EOS energy, evaluated without subtracting nearly equal
    # logarithmic and reciprocal terms at small pressure.
    correction=0.;J=np.linalg.det(F)
    for i,K in enumerate(data.fluid_bulk):
        if K==0:continue
        x=p/K;r=1+x
        raw=r*(np.log(r)+1/r-1)
        stable=(1+x)*np.log1p(x)-x
        correction+=J*state['fractions'][i]*K*(stable-raw)
    return state['energy']+correction


def generate(path,mesh,data,S,p,coeff):
    active=dict(type='ADReferenceDamageEnergy',displacements="'ux uy'",damage='d',pressure_w='pw',gas_saturation='sg',capillary_offset=0,capillary_curvature=0)
    for name,values in [('G',data.G),('K',data.K),('K_s',data.Ks),('reference_fraction',data.phi0),('reference_density',data.rho0),('fluid_bulk',data.fluid_bulk),('toughness',data.Gc),('length',data.ell),('degradation_shape',data.shape)]:
        active[name]="'"+' '.join(map(str,values))+"'"
    entries=[('Mesh',dict(disk=dict(type='FileMeshGenerator',file=str(mesh.resolve())))),
        ('Variables',dict(ux=dict(order='SECOND'),uy=dict(order='SECOND'),amplitudes=dict(family='SCALAR',order='NINTH'))),
        ('AuxVariables',dict(d=dict(initial_condition=0),pw=dict(initial_condition=p),sg=dict(initial_condition=S))),
        ('Functions',dict(remote_p=dict(type='ConstantFunction',value=p))),
        ('UserObjects',dict(exterior=dict(type='QuarterCircleExteriorData',G=coeff['G'],K=coeff['K'],radius=16,modes=4,biot_coefficient=coeff['B'],remote_pressure='remote_p'))),
        ('Materials',dict(active=active)),
        ('Kernels',{u:dict(type='ADFractureMixtureMomentum',variable=u,component=i,include_inertia='false',fluid_phases="''") for i,u in enumerate(['ux','uy'])}),
        ('ScalarKernels',dict(norm=dict(type='ADQuarterCircleExteriorModes',variable='amplitudes',exterior='exterior'))),
        ('BCs',{**{u:dict(type='ADQuarterCircleExterior',variable=u,component=i,boundary='outer',amplitudes='amplitudes',exterior='exterior') for i,u in enumerate(['ux','uy'])},
            'sym_x':dict(type='DirichletBC',variable='ux',boundary='symmetry_x',value=0),
            'sym_y':dict(type='DirichletBC',variable='uy',boundary='symmetry_y',value=0)}),
        ('Postprocessors',{**{'modal_'+str(i):dict(type='ScalarVariable',variable='amplitudes',component=i) for i in range(9)},
            'stored_energy':dict(type='ADElementIntegralMaterialProperty',mat_prop='fracture_reference_energy'),
            'current_volume':dict(type='ADElementIntegralMaterialProperty',mat_prop='fracture_J')})]
    text=''.join(section(title,[block(n,p) for n,p in values.items()]) for title,values in entries)
    text+='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-13
  nl_rel_tol = 1e-11
  nl_max_its = 16
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = NINTH
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
'''
    path.write_text(text)


def audit(points,cells,boundary,u,c,data,S,p,coeff):
    G,K=coeff['G'],coeff['K'];D,L=stiffness(G,K,16.,4)
    E,_=remote(G,K,coeff['B'],p,0.,0.);linear=float(E[0,0])
    def equation(e):
        F=np.diag([1+e,1+e,1.]);return pressure_transform_P00(F,p,S,data)+2*G*(e-linear)
    nonlinear=float(brentq(equation,-.01,.01,xtol=1e-13))
    q,w=np.polynomial.legendre.leggauss(5);energy=volume=bulk_work=0.;minimum_pore=1.
    for ids in cells:
        xy=points[ids]
        for i,xi in enumerate(q):
            for j,eta in enumerate(q):
                N,dN=shape(xi,eta);mapping=xy.T@dN;gradient=u[ids].T@dN@np.linalg.inv(mapping)
                F=np.eye(3);F[:2,:2]+=gradient;direction=np.zeros((3,3));direction[:2,:2]=gradient
                weight=w[i]*w[j]*np.linalg.det(mapping);state=evaluate(F,0.,np.zeros(3),p,S,data)
                energy+=weight*stable_energy(state,F,p,S,data);volume+=weight*np.linalg.det(F)
                minimum_pore=min(minimum_pore,float(sum(state['fractions'])))
                step=.05
                def potential(t):return evaluate(F+t*direction,0.,np.zeros(3),p,S,data)['potential']
                derivative=(-potential(2*step)+8*potential(step)-8*potential(-step)+potential(-2*step))/(12*step)
                bulk_work+=weight*derivative
    b=np.zeros(9);far_b=np.zeros(9)
    for tag,ids1 in boundary:
        if tag!=4:continue
        ids=np.array(ids1)-1;xy=points[ids]
        for z,weight in zip(q,w):
            N=np.array([z*(z-1)/2,z*(z+1)/2,1-z*z]);tangent=np.array([z-.5,z+.5,-2*z])@xy;pos=N@xy
            r=np.linalg.norm(pos);er=pos/r;et=np.array([-er[1],er[0]]);theta=np.arctan2(pos[1],pos[0])
            H=np.zeros((2,9));H[:,0]=er
            for h in range(4):
                n=2*(h+1);H[:,1+2*h]=er*np.cos(n*theta);H[:,2+2*h]=et*np.sin(n*theta)
            measure=weight*16*np.linalg.det(np.array([pos,tangent]))/(r*r)
            b+=measure*(H.T@(N@u[ids]));far_b+=measure*(H.T@(E@pos))
    projection=float(np.max(abs(b-far_b-L*c)));assert projection<2e-10,projection
    exterior=float(b@D@c);defect=abs(bulk_work+exterior)/max(abs(bulk_work),abs(exterior),1e-20)
    assert defect<2e-6,(p,defect,bulk_work,exterior)
    error=float(np.max(np.linalg.norm(u-nonlinear*points,axis=1))/(max(abs(nonlinear),1e-20)*16))
    assert error<.02 and minimum_pore>0,(error,minimum_pore)
    return dict(linear_exterior_dilation=linear,independent_finite_circle_dilation=nonlinear,
        finite_to_linear_relative_difference=abs(nonlinear-linear)/abs(linear),
        affine_finite_reference_relative_field_error=error,modal_projection_defect=projection,
        independent_stored_energy=energy,independent_current_volume=volume,
        pressure_transform_bulk_virtual_work=bulk_work,loaded_exterior_virtual_work=exterior,
        relative_virtual_work_defect=defect,perturbation_exterior_energy=float(.5*c@(L*(D@c))),
        particular_field_cross_work=float(c@D@far_b),minimum_sampled_pore_fraction=minimum_pore)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);parser.add_argument('--preflight',action='store_true')
    parser.add_argument('--app',default='.agent-runtime/loaded-exterior-cohort-r1/moose_app/four_phase_fracture-opt');args=parser.parse_args()
    root=Path('.agent-runtime/reference-model/wilson-landis')/args.name;output=Path('build/reference-model/wilson-landis')/args.name;target=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not root.exists() and not output.exists() and not target.exists();root.mkdir(parents=True);output.mkdir(parents=True)
    app=Path(args.app).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';before=sha(library);records=[]
    specs=[(2,False,.002,1)] if args.preflight else [(2,two,p,1) for two in [False,True] for p in [.004,.002,.001]]+[(4,two,.002,1) for two in [False,True]]+[(2,True,.002,2)]
    for n,two,p,ranks in specs:
        name=f'n{n}-'+('AB-gas-water' if two else 'A-water')+f'-p{p:g}-mpi{ranks}'.replace('.','p')
        data=material(two);S=.25 if two else 0.;coeff=from_reference_data(data)
        mesh=root/(name+'.msh');deck=root/(name+'.i');points,cells,boundary=quarter_disk(mesh,cells=n,radial_cells=2*n)
        generate(deck,mesh,data,S,p,coeff);base=output/name;logfile=root/(name+'.log')
        command=[str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
        env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
        if ranks==1:env['LD_PRELOAD']=str(library)
        else:command=['mpiexec','-n',str(ranks),'env','LD_PRELOAD='+str(library),*command]
        observed={}
        with logfile.open('w') as log:
            child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
            while child.poll() is None:
                for proc in Path('/proc').glob('[0-9]*'):
                    try:
                        argv=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                        if argv[0]!=str(app) or str(deck) not in argv:continue
                        st=proc.joinpath('stat').read_text().split(') ',1)[1].split()
                        paths={str(Path(l.split()[-1]).resolve()) for l in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in l}
                        if paths:observed[proc.name]=dict(birth=st[19],libraries={p:sha(p) for p in paths})
                    except (FileNotFoundError,PermissionError,ProcessLookupError):pass
                time.sleep(.03)
        assert child.returncode==0 and len(observed)==ranks,(name,child.returncode,logfile,observed)
        assert all(set(x['libraries'].values())=={before} for x in observed.values())
        with Dataset(base.with_suffix('.e')) as e:
            xy=np.array([e['coordx'][:],e['coordy'][:]]).T;names=list(chartostring(e['name_nod_var'][:]))
            nodal=np.array([e[f'vals_nod_var{names.index(v)+1}'][-1] for v in ['ux','uy']]).T
        lookup={tuple(np.round(x,10)):i for i,x in enumerate(xy)};u=nodal[[lookup[tuple(np.round(x,10))] for x in points]]
        with base.with_suffix('.csv').open() as f:row=list(csv.DictReader(f))[-1]
        c=np.array([float(row['modal_'+str(i)]) for i in range(9)])
        check=audit(points,cells,boundary,u,c,data,S,p,coeff)
        e_defect=abs(float(row['stored_energy'])/check['independent_stored_energy']-1);v_defect=abs(float(row['current_volume'])/check['independent_current_volume']-1)
        assert e_defect<2e-9 and v_defect<2e-12,(name,e_defect,v_defect)
        records.append(dict(case=name,core_subdivisions=n,pressure=p,two_solids=two,gas_saturation=S,ranks=ranks,
            exterior_coefficients=coeff,checks=check,compiled_energy_relative_defect=e_defect,compiled_volume_relative_defect=v_defect,
            actual_processes=observed,command=command,exit_code=child.returncode,
            bindings={str(f):sha(f) for f in [mesh,deck,logfile,base.with_suffix('.e'),base.with_suffix('.csv')]}))
        print(name,check['finite_to_linear_relative_difference'],check['relative_virtual_work_defect'],check['affine_finite_reference_relative_field_error'],flush=True)
    if not args.preflight:
        for two in [False,True]:
            seq=[r for r in records if r['two_solids']==two and r['core_subdivisions']==2 and r['ranks']==1]
            dif=[r['checks']['finite_to_linear_relative_difference'] for r in seq]
            assert dif[1]<.6*dif[0] and dif[2]<.6*dif[1],dif
            old=next(r for r in seq if r['pressure']==.002);new=next(r for r in records if r['two_solids']==two and r['core_subdivisions']==4)
            assert new['checks']['affine_finite_reference_relative_field_error']<old['checks']['affine_finite_reference_relative_field_error']/2
    assert sha(library)==before
    sources=[Path(__file__),Path(__file__).with_name('verify_circular_finite_solid.py'),Path(__file__).with_name('exterior_phase_properties.py'),Path(__file__).with_name('verify_exterior_loaded_reference.py'),Path(__file__).with_name('circular_mesh.py'),Path(__file__).parents[1]/'model.py']
    target.write_text(json.dumps(dict(scope=__doc__,passed=True,preflight_only=args.preflight,cases=records,library_sha256=before,
        authority=['eq:active-exterior-parent-aggregation','eq:active-exterior-reference-coefficients','eq:active-exterior-loaded-functional','eq:active-exterior-loaded-field-row'],
        limitations=['Prescribed pressure and fixed damage; no phase mass or entropy solve.','Linear exterior reference tangent; finite interior approaches it as pressure/strain vanish.','No growing crack or source-figure adoption.'],bindings={str(p):sha(p) for p in sources}),indent=2)+'\n');print(target)


if __name__=='__main__':main()
