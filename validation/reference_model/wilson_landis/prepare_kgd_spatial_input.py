"""Prepare a mesh-refinement input while preserving the finite solid and exterior.

Reproduce the qualified coarse mesh exactly before refining its core axes.
This input/geometry check supplies no equilibrium or hydraulic evidence.
The refined preparation must pass its own original audits before loading.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
from graded_circular_core import quarter_disk_axes
from circular_kgd_fields import basis

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source');parser.add_argument('--spacing',type=float,required=True)
    parser.add_argument('--name',required=True);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');run=json.loads(source.read_text())
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
    for path,h in run['bindings'].items():assert sha(path)==h,path
    p=run['parameters'];assert p['stage']=='mechanical_preparation' and p['beta_s']==0
    assert p['material_interface']=='one_solid_s_g_w' and 0<a.spacing<p['spacing']
    source_deck=Path(run['command'][run['command'].index('-i')+1]);old=source_deck.read_text()
    source_mesh=Path(p['reference_mesh_runtime_path'])
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;runtime.mkdir(exist_ok=False)
    x0=np.asarray(p['core_x_edges']);y0=np.asarray(p['core_y_edges'])
    control=runtime/'coarse-reproduction.msh'
    quarter_disk_axes(control,x0,y0,p['radius'],p['radial_cells'])
    assert sha(control)==sha(source_mesh),'Refinement must reproduce the exact qualified geometry first.'
    axes=[]
    for edge in [x0,y0]:
        intervals=round(edge[-1]/a.spacing);assert abs(intervals*a.spacing-edge[-1])<1e-12
        axes.append(np.linspace(0,edge[-1],intervals+1))
    x,y=axes;mesh=runtime/'disk.msh'
    points,cells,boundary=quarter_disk_axes(mesh,x,y,p['radius'],p['radial_cells'])
    original_file=re.search(r'^    file = (.+)$',old,re.M);assert original_file
    assert Path(original_file[1]).resolve()==source_mesh.resolve()
    text=old[:original_file.start(1)]+str(mesh.resolve())+old[original_file.end(1):]
    restored=text.replace(str(mesh.resolve()),original_file[1]);assert restored==old
    deck=runtime/'prepare.i';deck.write_text(text)
    coordinates=points[cells];q,w=np.polynomial.legendre.leggauss(3);minimum=float('inf');area=0.
    for xi,wx in zip(q,w):
        for eta,wy in zip(q,w):
            _,G,_,_=basis(xi,eta);det=np.linalg.det(np.einsum('eni,nj->eij',coordinates,G[0]))
            minimum=min(minimum,float(det.min()));area+=float(det.sum()*wx*wy)
    assert minimum>0
    inside=np.all((coordinates[:,:,:2]>=-1e-10)&(coordinates[:,:,:2]<=np.array([x[-1],y[-1]])+1e-10),axis=(1,2))
    assert int(inside.sum())==(len(x)-1)*(len(y)-1)
    width=np.linalg.norm(coordinates[inside,1]-coordinates[inside,0],axis=1)
    height=np.linalg.norm(coordinates[inside,3]-coordinates[inside,0],axis=1)
    np.testing.assert_allclose(width,a.spacing,rtol=0,atol=1e-12);np.testing.assert_allclose(height,a.spacing,rtol=0,atol=1e-12)
    assert np.any(abs(x-p['initial_half_length'])<1e-12)
    parameters=dict(p,name=a.name,spacing=a.spacing,core_x_edges=x.tolist(),core_y_edges=y.tolist(),reference_mesh_runtime_path=str(mesh))
    record=dict(scope=__doc__,input_and_geometry_preflight_passed=True,application_executed=False,
        parameters=parameters,deck=str(deck),source_preparation=a.source,
        exact_coarse_mesh_reproduced=True,only_preparation_input_change='Mesh file; all equations, material data, modal exterior, solver and quadrature retained',
        source_field_used_as_initial_guess=False,source_solution_transferred=False,
        bulk_elements=len(cells),nodes=len(points),core_elements=int(inside.sum()),outer_faces=sum(tag==4 for tag,_ in boundary),
        minimum_sampled_reference_Jacobian=minimum,reference_area=area,
        core_spacing_range=[float(min(width.min(),height.min())),float(max(width.max(),height.max()))],
        own_equilibrium_and_domain_audits_required=True,hydraulic_loading_qualified=False,spatial_convergence_established=False,
        bindings={str(path):sha(path) for path in [Path(__file__),source,source_deck,source_mesh,control,mesh,deck,Path(__file__).with_name('graded_circular_core.py'),Path(__file__).with_name('circular_kgd_fields.py')]})
    out=E/(a.name+'-input.json');assert not out.exists();out.write_text(json.dumps(record,indent=2)+'\n');print(out,flush=True)

if __name__=='__main__':main()
