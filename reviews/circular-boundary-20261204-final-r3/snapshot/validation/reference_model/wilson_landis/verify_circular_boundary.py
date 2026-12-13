"""Compare compiled boundary assembly to an independent discrete saddle system.

The algebraic volume mass matrix only anchors this diagnostic. It is not a
solid constitutive law and is never used by a physical benchmark.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.sparse import lil_matrix, bmat, csr_matrix, block_diag
from scipy.sparse.linalg import spsolve

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from circular_mesh import quarter_disk, shape
from verify_circular_exterior import restoring_matrix


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def matrices(points, cells, boundary, modes, G=.375, bulk=.625, radius=16., omit_coupling=False):
    count, size = len(points), 1+2*modes
    M = lil_matrix((count,count)); f = np.zeros((count,2)); C = np.zeros((2*count,size))
    nodes, weights = np.polynomial.legendre.leggauss(5)
    D = np.zeros((size,size)); L = np.ones(size)*np.pi*radius/4; L[0] *= 2
    D[0,0] = restoring_matrix(0,G,bulk-2*G/3,radius)[0,0]
    for k in range(modes):
        a = 1+2*k; D[a:a+2,a:a+2] = restoring_matrix(2*(k+1),G,bulk-2*G/3,radius)
    if omit_coupling: D = np.diag(np.diag(D))
    for ids in cells:
        xy = points[ids]; local = np.zeros((9,9)); load = np.zeros((9,2))
        for i, xi in enumerate(nodes):
            for j, eta in enumerate(nodes):
                N, dN = shape(xi,eta); x,y = N@xy
                w = weights[i]*weights[j]*np.linalg.det(xy.T@dN)
                local += w*np.outer(N,N)
                load += w*N[:,None]*np.array([.1*x+.005*x*y,-.07*y+.004*x*y])
        for i,a in enumerate(ids):
            f[a] += load[i]
            for j,b in enumerate(ids): M[a,b] += local[i,j]
    for tag, ids in boundary:
        if tag != 4: continue
        ids = np.array(ids)-1; xy = points[ids]
        for s,w in zip(nodes,weights):
            N = np.array([s*(s-1)/2,s*(s+1)/2,1-s*s])
            dN = np.array([s-.5,s+.5,-2*s]); position = N@xy; tangent = dN@xy
            r = np.linalg.norm(position); er = position/r; et = np.array([-er[1],er[0]])
            theta = np.arctan2(position[1],position[0])
            H = np.zeros((2,size)); H[:,0] = er
            for k in range(modes):
                n = 2*(k+1); H[:,1+2*k] = er*np.cos(n*theta); H[:,2+2*k] = et*np.sin(n*theta)
            # Direct polar derivative, independent of the compiled normal formula.
            measure = w*radius*np.linalg.det(np.array([position,tangent]))/(r*r)
            for component in (0,1):
                C[component*count+ids] += measure*N[:,None]*(H@D)[component]
    M = M.tocsr(); S = L[:,None]*D
    A = bmat([[block_diag([M,M]),csr_matrix(C)],[csr_matrix(C.T),csr_matrix(-S)]],format='csr')
    load = np.r_[f[:,0],f[:,1],np.zeros(size)]
    fixed = np.r_[np.flatnonzero(abs(points[:,0])<1e-12),count+np.flatnonzero(abs(points[:,1])<1e-12)]
    free = np.setdiff1d(np.arange(A.shape[0]),fixed)
    solution = np.zeros(A.shape[0]); solution[free] = spsolve(A[free][:,free],load[free])
    return solution,A,load,free,C,S


def generate(path, mesh, modes, G=.375, bulk=.625):
    order = {1:'FIRST',5:'FIFTH',9:'NINTH'}[1+2*modes]
    entries = [('Mesh',{'disk':dict(type='FileMeshGenerator',file=str(mesh.resolve()))}),
        ('Variables',{'ux':dict(order='SECOND'),'uy':dict(order='SECOND'),
                      'amplitudes':dict(family='SCALAR',order=order)}),
        ('Functions',{'fx':dict(type='ParsedFunction',expression="'.1*x+.005*x*y'"),
                      'fy':dict(type='ParsedFunction',expression="'-.07*y+.004*x*y'")}),
        ('UserObjects',{'exterior':dict(type='QuarterCircleExteriorData',G=G,K=bulk,radius=16,modes=modes)}),
        ('Kernels',{**{v:dict(type='ADReaction',variable=v) for v in ['ux','uy']},
                    **{v+'_source':dict(type='ADBodyForce',variable=v,function=f) for v,f in [('ux','fx'),('uy','fy')]}}),
        ('ScalarKernels',{'norm':dict(type='ADQuarterCircleExteriorModes',variable='amplitudes',exterior='exterior')}),
        ('BCs',{**{v:dict(type='ADQuarterCircleExterior',variable=v,component=i,boundary='outer',
                          amplitudes='amplitudes',exterior='exterior') for i,v in enumerate(['ux','uy'])},
                'sym_x':dict(type='DirichletBC',variable='ux',boundary='symmetry_x',value=0),
                'sym_y':dict(type='DirichletBC',variable='uy',boundary='symmetry_y',value=0)}),
        ('Postprocessors',{'modal_'+str(i):dict(type='ScalarVariable',variable='amplitudes',component=i) for i in range(1+2*modes)})]
    text = ''.join(section(title,[block(n,p) for n,p in values.items()]) for title,values in entries)
    text += """[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-11
  nl_rel_tol = 1e-10
  nl_max_its = 5
  petsc_options = '-snes_test_jacobian'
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
    path.write_text(text)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name',default='circular-boundary-discrete-r2')
    parser.add_argument('--app',default='.agent-runtime/circular-exterior-cohort-r2/moose_app/four_phase_fracture-opt')
    parser.add_argument('--G',type=float,default=.375)
    parser.add_argument('--K',type=float,default=.625)
    parser.add_argument('--only-small-mode-case',action='store_true')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    assert not evidence.exists() and not runtime.exists() and not output.exists()
    runtime.mkdir(parents=True); output.mkdir(parents=True)
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library); env = dict(os.environ,LD_PRELOAD=str(library),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    records = []
    for n,modes in ([(4,2)] if args.only_small_mode_case else [(4,0),(4,2),(4,4),(8,4)]):
        name = f'n{n}-m{modes}'; mesh = runtime/(name+'.msh'); deck = runtime/(name+'.i')
        points,cells,boundary = quarter_disk(mesh,cells=n,radial_cells=2*n)
        generate(deck,mesh,modes,args.G,args.K)
        reference,A,load,free,C,S = matrices(points,cells,boundary,modes,G=args.G,bulk=args.K)
        log_path = runtime/(name+'.log'); base = output/name
        command = [str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
        observed = set()
        with log_path.open('w') as log:
            child = subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
            while child.poll() is None:
                try: lines = Path(f'/proc/{child.pid}/maps').read_text().splitlines()
                except FileNotFoundError: lines = []
                observed.update(str(Path(l.split()[-1]).resolve()) for l in lines if 'libfour_phase_fracture-opt.so' in l)
                time.sleep(.02)
        assert child.returncode == 0,(name,log_path)
        assert observed == {str(library)},observed
        with Dataset(str(base)+'.e') as e:
            xy = np.array([e['coordx'][:],e['coordy'][:]]).T
            names = list(chartostring(e['name_nod_var'][:]))
            nodal = [np.asarray(e[f'vals_nod_var{names.index(v)+1}'][-1]) for v in ['ux','uy']]
        lookup = {tuple(np.round(v,10)):i for i,v in enumerate(xy)}
        indices = np.array([lookup[tuple(np.round(v,10))] for v in points])
        with Path(str(base)+'.csv').open() as f: row = list(csv.DictReader(f))[-1]
        modal = np.array([float(row['modal_'+str(i)]) for i in range(1+2*modes)])
        actual = np.r_[nodal[0][indices],nodal[1][indices],modal]
        defect = np.max(abs(actual-reference))/max(1.,np.max(abs(reference)))
        residual = np.max(abs((A@actual-load)[free]))
        q = actual[2*len(points):]; u = actual[:2*len(points)]
        work_defect = abs((u@C@q)/(q@S@q)-1)
        ratios = [float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',log_path.read_text())]
        assert defect < 2e-9 and residual < 2e-9 and work_defect < 2e-9,(name,defect,residual,work_defect)
        assert ratios and max(ratios)<2e-6,(name,ratios)
        negative = None
        if modes:
            wrong,*_ = matrices(points,cells,boundary,modes,G=args.G,bulk=args.K,omit_coupling=True)
            negative = float(np.max(abs(wrong-reference)))
            assert negative>1e-5
        record = dict(case=name,cells=len(cells),modes=modes,maximum_solution_relative_defect=float(defect),
                      independent_residual_maximum=float(residual),relative_boundary_work_defect=float(work_defect),
                      jacobian_frobenius_defects=ratios,omitted_coupling_maximum_solution_change=negative,
                      command=command,exit_code=child.returncode,actual_libraries=sorted(observed),modal_amplitudes=modal.tolist(),
                      bindings={str(p):sha(p) for p in [mesh,deck,log_path,Path(str(base)+'.csv'),Path(str(base)+'.e')]})
        records.append(record); print(name,defect,residual,work_defect,max(ratios),flush=True)
    assert sha(library)==library_hash
    sources=[Path(__file__),Path(__file__).with_name('circular_mesh.py'),Path(__file__).with_name('verify_circular_exterior.py')]
    evidence.write_text(json.dumps(dict(scope='Boundary-only algebraic diagnostic with independent volume mass and saddle assembly; not a mechanical material, fracture, flow or source-figure result.',
        authority=['eq:active-exterior-functional','eq:active-exterior-modal-row','eq:active-exterior-field-row','eq:active-exterior-circle-measure'],
        G=args.G,K=args.K,cases=records,app=str(app),app_sha256=sha(app),library=str(library),library_sha256=library_hash,
        source_sha256={str(p):sha(p) for p in sources}),indent=2)+'\n')


if __name__=='__main__': main()
