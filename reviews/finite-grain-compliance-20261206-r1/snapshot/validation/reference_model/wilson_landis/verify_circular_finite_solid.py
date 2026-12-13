"""Pressure-controlled finite-material mechanical patch with circular exterior.

Damage and pore pressure are prescribed. This checks boundary/material work
and geometric refinement, not fluid-mass transport or fracture propagation.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import time

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate, properties
from input_file import block, section
from circular_mesh import quarter_disk, shape
from verify_circular_exterior import restoring_matrix


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def material(two_solids):
    return Data(G=np.array([.2,.175] if two_solids else [.375,0.]),
                K=np.array([.3,.325] if two_solids else [.625,0.]),
                Ks=np.array([2.,3.] if two_solids else [.625/.55,1.]),
                phi0=np.array([.4,.5] if two_solids else [.9,0.]),rho0=np.ones(4),
                fluid_bulk=np.array([.5,5.]),Gc=np.array([.04,.06]),ell=np.array([.6,.8]),
                shape=np.array([1.01,1.01]),capillary_offset=0.,capillary_curvature=0.)


def generate(deck,mesh,data,S,pressure,modes=4):
    active=dict(type='ADReferenceDamageEnergy',displacements="'ux uy'",damage='d',pressure_w='pw',gas_saturation='sg',
                capillary_offset=0,capillary_curvature=0)
    for name,values in [('G',data.G),('K',data.K),('K_s',data.Ks),('reference_fraction',data.phi0),
                        ('reference_density',data.rho0),('fluid_bulk',data.fluid_bulk),('toughness',data.Gc),
                        ('length',data.ell),('degradation_shape',data.shape)]:
        active[name]="'"+' '.join(map(str,values))+"'"
    entries=[('Mesh',{'disk':dict(type='FileMeshGenerator',file=str(mesh.resolve()))}),
        ('Variables',{'ux':dict(order='SECOND'),'uy':dict(order='SECOND'),
                      'amplitudes':dict(family='SCALAR',order='NINTH')}),
        ('AuxVariables',{'d':dict(initial_condition=0),'pw':dict(initial_condition=0),'sg':dict(initial_condition=S)}),
        ('Functions',{'load':dict(type='ConstantFunction',value=-pressure)}),
        ('UserObjects',{'exterior':dict(type='QuarterCircleExteriorData',G=.375,K=.625,radius=16,modes=modes)}),
        ('Materials',{'active':active}),
        ('Kernels',{v:dict(type='ADFractureMixtureMomentum',variable=v,component=i,include_inertia='false',fluid_phases="''")
                    for i,v in enumerate(['ux','uy'])}),
        ('ScalarKernels',{'norm':dict(type='ADQuarterCircleExteriorModes',variable='amplitudes',exterior='exterior')}),
        ('BCs',{**{v:dict(type='ADQuarterCircleExterior',variable=v,component=i,boundary='outer',amplitudes='amplitudes',exterior='exterior')
                  for i,v in enumerate(['ux','uy'])},
                **{v+'_load':dict(type='ADFractureReservoirTraction',variable=v,component=i,boundary='outer',pressure='load')
                  for i,v in enumerate(['ux','uy'])},
                'sym_x':dict(type='DirichletBC',variable='ux',boundary='symmetry_x',value=0),
                'sym_y':dict(type='DirichletBC',variable='uy',boundary='symmetry_y',value=0)}),
        ('Postprocessors',{**{'modal_'+str(i):dict(type='ScalarVariable',variable='amplitudes',component=i) for i in range(1+2*modes)},
                           'stored_energy':dict(type='ADElementIntegralMaterialProperty',mat_prop='fracture_reference_energy'),
                           'current_volume':dict(type='ADElementIntegralMaterialProperty',mat_prop='fracture_J')})]
    text=''.join(section(title,[block(n,p) for n,p in values.items()]) for title,values in entries)
    text+="""[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-10
  nl_max_its = 12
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
"""
    deck.write_text(text)


def audit(points,cells,boundary,u,q,data,S,pressure,modes=4):
    nodes,weights=np.polynomial.legendre.leggauss(5)
    energy=volume=bulk_work=pressure_work=0.; margin=float('inf'); delta=1e-4
    for ids in cells:
        xy=points[ids]; displacement=u[ids]
        for i,xi in enumerate(nodes):
            for j,eta in enumerate(nodes):
                N,dN=shape(xi,eta); mapping=xy.T@dN; grad=displacement.T@dN@np.linalg.inv(mapping)
                F=np.eye(3);F[:2,:2]+=grad; direction=np.zeros((3,3));direction[:2,:2]=grad
                w=weights[i]*weights[j]*np.linalg.det(mapping)
                state=evaluate(F,0.,np.zeros(3),0.,S,data)
                energy+=w*state['energy'];volume+=w*np.linalg.det(F)
                plus=evaluate(F+delta*direction,0.,np.zeros(3),0.,S,data)['energy']
                minus=evaluate(F-delta*direction,0.,np.zeros(3),0.,S,data)['energy']
                bulk_work+=w*(plus-minus)/(2*delta)
                pressure_work+=w*pressure*(np.linalg.det(F+delta*direction)-np.linalg.det(F-delta*direction))/(2*delta)
                margin=min(margin,float(np.min(state['fractions'][state['fractions']>0])))
    b=np.zeros(1+2*modes)
    for tag,ids in boundary:
        if tag!=4:continue
        ids=np.array(ids)-1;xy=points[ids]
        for s,w in zip(nodes,weights):
            N=np.array([s*(s-1)/2,s*(s+1)/2,1-s*s]);dN=np.array([s-.5,s+.5,-2*s])
            pos=N@xy;tangent=dN@xy;r=np.linalg.norm(pos);er=pos/r;et=np.array([-er[1],er[0]])
            theta=np.arctan2(pos[1],pos[0]);trace=N@u[ids]
            measure=w*16*np.linalg.det(np.array([pos,tangent]))/(r*r)
            b[0]+=measure*np.dot(er,trace)
            for k in range(modes):
                n=2*(k+1);b[1+2*k]+=measure*np.dot(er,trace)*np.cos(n*theta)
                b[2+2*k]+=measure*np.dot(et,trace)*np.sin(n*theta)
    L=np.ones(len(q))*np.pi*16/4;L[0]*=2
    D=np.zeros((len(q),len(q)));D[0,0]=2*.375/16
    for k in range(modes):
        a=1+2*k;D[a:a+2,a:a+2]=restoring_matrix(2*(k+1),.375,.625-2*.375/3,16)
    exterior_work=b@D@q
    work_defect=abs(bulk_work+exterior_work-pressure_work)/abs(pressure_work)
    modal_defect=np.max(abs(q-b/L))
    assert work_defect<2e-6 and modal_defect<2e-10,(work_defect,modal_defect)
    return dict(independent_stored_energy=energy,independent_current_volume=volume,
                bulk_virtual_work=bulk_work,exterior_virtual_work=exterior_work,applied_virtual_work=pressure_work,
                relative_virtual_work_defect=work_defect,modal_projection_maximum_defect=float(modal_defect),
                exterior_energy=float(.5*q@(L[:,None]*D)@q),minimum_active_fluid_fraction=margin)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',default='circular-finite-solid-r1')
    parser.add_argument('--app',default='.agent-runtime/circular-exterior-cohort-r2/moose_app/four_phase_fracture-opt')
    args=parser.parse_args();evidence=Path('validation/evidence/reference-model')/(args.name+'.json')
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/args.name;output=Path('build/reference-model/wilson-landis')/args.name
    assert not evidence.exists() and not runtime.exists() and not output.exists()
    runtime.mkdir(parents=True);output.mkdir(parents=True)
    app=Path(args.app).resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();library_hash=sha(library)
    env=dict(os.environ,LD_PRELOAD=str(library),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    dilation=.001;F=np.diag([1+dilation,1+dilation,1.]);data=material(False)
    P=properties(F,0.,np.zeros(3),0.,0.,data)['fracture_P00'];pressure=(P+2*.375*dilation)/(1+dilation)
    records=[];saved={}
    for n in [4,8]:
        for two in [False,True]:
            data=material(two);S=.25 if two else 0.;name=f'n{n}-'+('AB-gas-water' if two else 'A-water')
            mesh=runtime/(name+'.msh');deck=runtime/(name+'.i');points,cells,boundary=quarter_disk(mesh,cells=n,radial_cells=2*n)
            generate(deck,mesh,data,S,pressure);base=output/name;log_path=runtime/(name+'.log')
            command=[str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)];observed=set()
            with log_path.open('w') as log:
                child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
                while child.poll() is None:
                    try:lines=Path(f'/proc/{child.pid}/maps').read_text().splitlines()
                    except FileNotFoundError:lines=[]
                    observed.update(str(Path(l.split()[-1]).resolve()) for l in lines if 'libfour_phase_fracture-opt.so' in l)
                    time.sleep(.02)
            assert child.returncode==0,(name,log_path);assert observed=={str(library)},observed
            with Dataset(str(base)+'.e') as e:
                xy=np.array([e['coordx'][:],e['coordy'][:]]).T;names=list(chartostring(e['name_nod_var'][:]))
                nodal=np.array([e[f'vals_nod_var{names.index(v)+1}'][-1] for v in ['ux','uy']]).T
            lookup={tuple(np.round(v,10)):i for i,v in enumerate(xy)};u=nodal[[lookup[tuple(np.round(v,10))] for v in points]]
            with Path(str(base)+'.csv').open() as f:row=list(csv.DictReader(f))[-1]
            q=np.array([float(row['modal_'+str(i)]) for i in range(9)])
            checks=audit(points,cells,boundary,u,q,data,S,pressure)
            energy_defect=abs(float(row['stored_energy'])/checks['independent_stored_energy']-1)
            volume_defect=abs(float(row['current_volume'])/checks['independent_current_volume']-1)
            assert energy_defect<2e-9 and volume_defect<2e-12,(energy_defect,volume_defect)
            error=float(np.max(np.linalg.norm(u-dilation*points,axis=1))/(dilation*16))
            assert error<.02,(name,error)
            if two: assert np.max(abs(u-saved[n]))<2e-10
            else:saved[n]=u
            records.append(dict(case=name,core_subdivisions=n,two_solids=two,gas_saturation=S,
                affine_displacement_error=error,compiled_energy_relative_defect=energy_defect,
                compiled_volume_relative_defect=volume_defect,checks=checks,modal_amplitudes=q.tolist(),
                command=command,exit_code=child.returncode,actual_libraries=sorted(observed),
                bindings={str(p):sha(p) for p in [mesh,deck,log_path,Path(str(base)+'.csv'),Path(str(base)+'.e')]}))
            print(name,error,checks['relative_virtual_work_defect'],flush=True)
    for two in [False,True]:
        errors=[r['affine_displacement_error'] for r in records if r['two_solids']==two]
        assert errors[1]<errors[0]/2,errors
    assert sha(library)==library_hash
    sources=[Path(__file__),Path(__file__).with_name('circular_mesh.py'),Path('validation/reference_model/model.py')]
    evidence.write_text(json.dumps(dict(scope='Finite-deformation pressure-controlled mechanical patch with fixed damage and pore pressure, prescribed follower traction and linear circular exterior. A/B gas-water specialization and geometry refinement, not phase-mass transport, fracture or source-figure verification.',
        dilation=dilation,target_F=F.tolist(),independent_P00=P,prescribed_tensile_cauchy_load=pressure,cases=records,
        app=str(app),app_sha256=sha(app),library=str(library),library_sha256=library_hash,
        source_sha256={str(p):sha(p) for p in sources}),indent=2)+'\n')


if __name__=='__main__':main()
