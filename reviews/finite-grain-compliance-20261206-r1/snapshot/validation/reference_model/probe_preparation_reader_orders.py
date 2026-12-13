"""Inspect mixed-order initial field transfer without constitutive evaluation.

A passive MOOSE problem exports raw Q2 displacement and Q1 damage for two
reader layouts. This is an initialization diagnostic, never flow evidence.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess

import numpy as np
from netCDF4 import Dataset,chartostring

from input_file import section,block


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);args=parser.parse_args()
    E=Path('validation/evidence/reference-model');output=E/(args.name+'.json');assert not output.exists()
    case='one-solid-intrinsic-nested-target8-via336-r1-prepare';old_path=E/(case+'.json');old=json.loads(old_path.read_text());assert old['exit_code']==0
    field=Path('build/reference-model')/(case+'.e');mesh=Path(old['parameters']['reference_mesh_runtime_path']);app=Path('.agent-runtime/hydraulic-small-opening-cohort-r2/moose_app/four_phase_fracture-opt').resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False);records=[];paths=[Path(__file__),old_path,field,mesh,app,library,Path(__file__).with_name('input_file.py')]
    for separate in [False,True]:
        name='separate_orders' if separate else 'single_second_order_reader'
        parts=dict(Mesh=dict(domain=dict(type='FileMeshGenerator',file=str(mesh.resolve())),starter=dict(type='BoundingBoxNodeSetGenerator',input='domain',new_boundary='starter',bottom_left="'2 2.99999999 0'",top_right="'4 3.00000001 0'")),
            Problem=dict(solve=False),Variables=dict(ux=dict(order='SECOND'),uy=dict(order='SECOND'),d={}),UserObjects={},ICs={},Kernels={})
        parts['UserObjects']['fields']=dict(type='SolutionUserObject',mesh=str(field.resolve()),system_variables="'ux uy'" if separate else "'ux uy d'",timestep='LATEST',nodal_variable_order='SECOND')
        if separate:parts['UserObjects']['damage']=dict(type='SolutionUserObject',mesh=str(field.resolve()),system_variables='d',timestep='LATEST',nodal_variable_order='FIRST')
        for var in ['ux','uy','d']:
            parts['ICs'][var]=dict(type='SolutionIC',variable=var,solution_uo='damage' if separate and var=='d' else 'fields',from_variable=var,from_subdomains='domain',block='domain')
            parts['Kernels'][var]=dict(type='NullKernel',variable=var)
        for var in ['ux','uy']:parts['ICs'][var+'_boundary']=dict(type='ConstantIC',variable=var,boundary="'left right top bottom'",value=0)
        parts['ICs']['d_starter']=dict(type='ConstantIC',variable='d',boundary='starter',value=1)
        text=''
        for title,entries in parts.items():
            if title=='Problem':text+='[Problem]\n  solve = false\n[]\n'
            else:text+=section(title,[block(n,v) for n,v in entries.items()])
        text+='[Executioner]\n  type = Steady\n[]\n[Outputs]\n  exodus = true\n[]\n'
        deck=runtime/(name+'.i');deck.write_text(text);base=Path('build/reference-model')/(args.name+'-'+name)
        log=runtime/(name+'.log')
        with log.open('w') as f:result=subprocess.run([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1'))
        row=dict(layout=name,exit_code=result.returncode)
        paths += [deck,log]
        if result.returncode==0:
            exodus=base.with_suffix('.e');paths.append(exodus)
            with Dataset(exodus) as f:
                conn=np.asarray(f['connect1'][:],int)-1;vertices=np.unique(conn[:,:4]);names=list(chartostring(f['name_nod_var'][:]))
                d=np.asarray(f[f'vals_nod_var{names.index("d")+1}'][0]);xyz=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])
                seed=vertices[(abs(xyz[vertices,1]-3)<1e-8)&(xyz[vertices,0]>=2-1e-12)&(xyz[vertices,0]<=4+1e-12)]
                index=int(vertices[np.argmax(d[vertices])]);row.update(vertex_damage_bounds=[float(d[vertices].min()),float(d[vertices].max())],maximum_seed_damage_error=float(np.max(abs(d[seed]-1.))),maximum_vertex_position=xyz[index].tolist())
        records.append(row)
    output.write_text(json.dumps(dict(scope=__doc__,records=records,constitutive_or_flow_verification_established=False,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(output,records)
    assert all(r['exit_code']==0 for r in records)


if __name__=='__main__':main()
