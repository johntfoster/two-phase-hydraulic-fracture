"""Static fixed-damage opening relaxation using only the active finite solid law."""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block,section


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('source');parser.add_argument('--name',required=True);parser.add_argument('--app',default='.agent-runtime/toughness-workspace-cohort/moose_app/four_phase_fracture-opt');args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model');source=evidence/(args.source+'.json');run=json.loads(source.read_text());p=run['parameters'];assert run['exit_code']==0
    target=evidence/(args.name+'.json');assert not target.exists()
    runtime=Path('.agent-runtime/reference-model/wilson-landis/orientation');out=Path('build/reference-model/wilson-landis/orientation')
    mesh=runtime/(args.source+'.msh');assert digest(mesh)==run['mesh_sha256']
    initial=out/(args.source+'.e');path=runtime/(args.name+'.i');base=out/args.name
    lower,upper=p['fully_damaged_band']
    active=dict(type='ADReferenceDamageEnergy',displacements="'ux uy'",damage='d',pressure_w='pressure',
        G="'.375 0'",K="'.625 0'",K_s="'1e14 1'",reference_fraction="'.8 0'",reference_density="'1 1 1 1'",
        fluid_bulk="'0 0'",toughness="'0 0'",length="'2 2'",degradation_shape="'1.01 1.01'")
    objects=[('Problem',{'type':'FractureProblem'}),
        ('Mesh',{'source':dict(type='FileMeshGenerator',file=str(mesh.resolve())),'quadratic':dict(type='ElementOrderConversionGenerator',input='source',conversion_type='SECOND_ORDER')}),
        ('Variables',{'ux':dict(order='SECOND'),'uy':dict(order='SECOND')}),
        ('AuxVariables',{'d':{},'pressure':{}}),
        ('Functions',{'opening':dict(type='ParsedFunction',expression=f"'if(y>0,{p['opening']/2},{-p['opening']/2})'"),
            'damage':dict(type='ParsedFunction',expression=f"'exp(-max(0,max({lower:.17g}-y,y-({upper:.17g})))/2)'" )}),
        ('UserObjects',{'source':dict(type='SolutionUserObject',mesh=str(initial.resolve()),system_variables="'zero uy'",timestep='LATEST',nodal_variable_order='SECOND')}),
        ('ICs',{'ux':dict(type='SolutionIC',variable='ux',solution_uo='source',from_variable='zero'),
            'uy':dict(type='SolutionIC',variable='uy',solution_uo='source',from_variable='uy'),
            'd':dict(type='FunctionIC',variable='d',function='damage')}),
        ('Materials',{'active':active}),
        ('Kernels',{u:dict(type='ADFractureMixtureMomentum',variable=u,component=i,include_inertia='false',fluid_phases="''") for i,u in enumerate(('ux','uy'))}),
        ('Postprocessors',{'energy':dict(type='ADElementIntegralMaterialProperty',mat_prop='fracture_reference_energy',execute_on="'INITIAL TIMESTEP_END'")}),
        ('Dampers',{u:dict(type='MaxIncrement',variable=u,max_increment=.001) for u in ('ux','uy')})]
    text=''
    for title,entries in objects:
        text+=section(title,[f'  type = {entries["type"]}'] if title=='Problem' else [block(name,value) for name,value in entries.items()])
    text+=section('BCs',[block('normal_opening',dict(type='FunctionDirichletBC',variable='uy',boundary='far',function='opening')),
        block('far_ux',dict(type='DirichletBC',variable='ux',boundary='far',value=0)),
        "  [Periodic]\n    [ends]\n      variable = 'ux uy'\n      primary = primary\n      secondary = secondary\n      translation = '"+str(p['length'])+" 0 0'\n    []\n  []"])
    text+='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-8
  nl_max_its = 80
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14 -mat_mumps_icntl_24 -mat_mumps_icntl_25 -mat_mumps_cntl_3 -snes_linesearch_type'
  petsc_options_value = 'preonly lu mumps 400 1 0 1e-12 basic'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  [fields]
    type = Exodus
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
'''
    path.write_text(text);app=Path(args.app).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';before=digest(library);driver=digest(Path(__file__))
    with path.with_suffix('.log').open('w') as output:
        result=subprocess.run([str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],env=dict(os.environ,LD_PRELOAD=str(library)),stdout=output,stderr=subprocess.STDOUT)
    rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    receipt=dict(scope='Fixed-damage, zero-pressure static geometry relaxation; sole finite solid law, Q2 displacement and periodic ends. Not a coupled flow or mass-history test.',parameters=p,source_case=args.source,exit_code=result.returncode,history=rows,
        input_sha256=digest(path),source_receipt_sha256=digest(source),source_exodus_sha256=digest(initial),library_sha256=before,library_unchanged_during_run=before==digest(library),driver_sha256=driver,driver_unchanged_during_run=driver==digest(Path(__file__)))
    target.write_text(json.dumps(receipt,indent=2)+'\n');print(args.name,result.returncode,flush=True)
    if result.returncode:raise RuntimeError(str(path.with_suffix('.log')))


if __name__=='__main__':main()
