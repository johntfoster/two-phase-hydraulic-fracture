"""One-solid intrinsic fracture with finite mechanical equilibrium preparation.

Prepare displacement/damage at uniform prescribed phase pressures/saturation,
then initialize fluid inventories on that state. A source-free first flow step
checks stationarity before injection. No source-figure or opening-resolution
agreement is implied. Preparation uses the same finite material, not a second law.
"""
from pathlib import Path
import argparse,copy,csv,hashlib,json,os,subprocess,time,shutil
from fracture_injection import generate
from input_file import block,section


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render(parts,tail):
    return '[Problem]\n  type = FractureProblem\n  recover_function_domain_errors = true\n[]\n'+''.join(section(title,[block(name,value) for name,value in entries.items()]) for title,entries in parts.items() if entries)+tail


def run(app,deck,base,runtime,name,parameters):
    library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();digest=sha(library)
    command=[str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    observed={}
    with (runtime/(name+'.log')).open('w') as log:
        child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,
            env=dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        (runtime/(name+'-handle.json')).write_text(json.dumps(dict(pid=child.pid,command=command),indent=2)+'\n')
        while child.poll() is None:
            q=Path('/proc')/str(child.pid)
            try:
                loaded={str(Path(line.split()[-1]).resolve()) for line in (q/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in line}
                if loaded and not observed:observed=dict(pid=child.pid,birth_ticks=int((q/'stat').read_text().rsplit(')',1)[1].split()[19]),libraries={p:sha(p) for p in loaded})
            except (FileNotFoundError,ProcessLookupError):pass
            time.sleep(.1)
    rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    paths=[Path(__file__),Path(__file__).with_name('fracture_injection.py'),Path(__file__).with_name('input_file.py'),deck,runtime/(name+'.log'),app,library]
    paths += [base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists()]
    if parameters.get('reference_mesh_runtime_path'):
        mesh=Path(parameters['reference_mesh_runtime_path'])
        assert sha(mesh)==parameters['reference_mesh_sha256']
        paths.append(mesh)
    if parameters.get('preparation_initial_guess'):
        old_receipt=Path('validation/evidence/reference-model')/(parameters['preparation_initial_guess']+'.json')
        old_field=Path('build/reference-model')/(parameters['preparation_initial_guess']+'.e')
        assert sha(old_receipt)==parameters['preparation_initial_guess_receipt_sha256']
        assert sha(old_field)==parameters['preparation_initial_guess_exodus_sha256']
        paths += [old_receipt,old_field]
    receipt=dict(scope=__doc__,parameters=parameters,exit_code=child.returncode,history=rows,observed_process=observed,
        library_sha256=digest,library_unchanged=sha(library)==digest,input_sha256=sha(deck),bindings={str(p):sha(p) for p in paths})
    target=Path('validation/evidence/reference-model')/(name+'.json');assert not target.exists();target.write_text(json.dumps(receipt,indent=2)+'\n')
    print(target,'exit',child.returncode,flush=True)
    if child.returncode or not observed or set(observed['libraries'].values())!={digest} or sha(library)!=digest:raise RuntimeError('Preserve failed stage: '+str(target))
    return receipt


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--cells',type=int,default=8)
    p.add_argument('--gas',type=float,default=0.);p.add_argument('--capillary-curvature',type=float,default=0.)
    p.add_argument('--dt',type=float,default=.01);p.add_argument('--end',type=float,default=.06);p.add_argument('--rate',type=float,default=.01)
    p.add_argument('--water-bulk',type=float,default=10.);p.add_argument('--gas-viscosity',type=float,default=.05);p.add_argument('--water-viscosity',type=float,default=.2)
    p.add_argument('--well-half-width',type=float,default=0.)
    p.add_argument('--source-start-time',type=float)
    p.add_argument('--mesh-file',help='Checked Gmsh QUAD9 input; staged by content hash before either solve.')
    p.add_argument('--preparation-initial-guess',help='Passed same-material mechanical preparation used only as a target-mesh initial guess.')
    p.add_argument('--prepare-only',action='store_true',help='Solve and record the mechanical preparation without initializing fluid masses.')
    p.add_argument('--quadrature-order',choices=['FIFTH','SEVENTH','NINTH'],default='FIFTH');p.add_argument('--prepared-from');p.add_argument('--app',default='.agent-runtime/hydraulic-small-opening-cohort-r2/moose_app/four_phase_fracture-opt');a=p.parse_args()
    if not 0<=a.gas<1:raise ValueError('Require absent gas or two positive fluid fractions.')
    if a.prepare_only and a.prepared_from:raise ValueError('Prepare-only creates a new equilibrium; do not combine it with prepared-from.')
    runtime=Path('.agent-runtime/reference-model')/a.name;assert not runtime.exists();runtime.mkdir()
    for name in [a.name,a.name+'-prepare']:
        assert not (Path('validation/evidence/reference-model')/(name+'.json')).exists()
        assert not (Path('build/reference-model')/(name+'.e')).exists()
    parts={};template=runtime/'template.i'
    material=generate(template,cells=a.cells,gas=a.gas,condensed=True,dt=a.dt,end=a.end,rate=a.rate,
        water_bulk=a.water_bulk,capillary_curvature=a.capillary_curvature,gas_viscosity=a.gas_viscosity,water_viscosity=a.water_viscosity,well_half_width=a.well_half_width,source_start_time=a.source_start_time,components=parts)
    mesh_parameters={};bulk="'0'"
    if a.mesh_file:
        source_mesh=Path(a.mesh_file)
        if source_mesh.suffix!='.msh':raise ValueError('File-mesh fixture requires a checked Gmsh .msh input.')
        digest=sha(source_mesh);staged=Path('.agent-runtime/reference-meshes')/(digest+'.msh')
        staged.parent.mkdir(parents=True,exist_ok=True)
        if not staged.exists():shutil.copyfile(source_mesh,staged);staged.chmod(0o444)
        assert sha(staged)==digest
        parts['Mesh']['domain']=dict(type='FileMeshGenerator',file=str(staged.resolve()))
        bulk='domain'
        mesh_parameters=dict(reference_mesh_kind='file_QUAD9',reference_mesh_sha256=digest,
            reference_mesh_runtime_path=str(staged),bulk_subdomain='domain')
    tail='[Executioner]\n'+template.read_text().split('[Executioner]\n',1)[1]
    tail=tail.replace('    order = FIFTH\n',f'    order = {a.quadrature_order}\n')
    prep=copy.deepcopy(parts)
    prep['Variables']={name:prep['Variables'][name] for name in ['ux','uy','d']}
    prep['AuxVariables']=dict(bounds_dummy={},pw={},sg=dict(initial_condition=a.gas))
    prep['Materials']={'active':copy.deepcopy(parts['Materials']['active'])}
    prep['Materials']['active'].pop('pressure_enrichment');prep['Materials']['active'].pop('saturation_enrichment',None)
    prep['Kernels']={name:copy.deepcopy(parts['Kernels'][name]) for name in ['aggregate_vsx','aggregate_vsy','damage']}
    for name in ['aggregate_vsx','aggregate_vsy']:prep['Kernels'][name]['fluid_phases']="''"
    prep['Kernels']['damage'].pop('rate_coefficient');prep['Kernels']['damage'].pop('rate_weight')
    prep['Bounds']['lower'].update(type='ConstantBounds',bound_value=0)
    prep['BCs']={name:prep['BCs'][name] for name in ['ux','uy','starter']}
    prep['Postprocessors']={'energy':dict(type='ADElementIntegralMaterialProperty',mat_prop='fracture_reference_energy',execute_on="'INITIAL TIMESTEP_END'")}
    for title in ['AuxKernels','UserObjects','DGKernels','ScalarKernels','DiracKernels']:prep[title]={}
    guess_parameters={}
    if a.preparation_initial_guess:
        old_receipt=Path('validation/evidence/reference-model')/(a.preparation_initial_guess+'.json')
        old=json.loads(old_receipt.read_text());old_parameters=old['parameters']
        assert old['exit_code']==0 and old_parameters['stage']=='mechanical_preparation'
        assert old_parameters['material_interface']=='one_solid_s_g_w' and old_parameters['material']==material
        for key,value in [('gas',a.gas),('capillary_curvature',a.capillary_curvature),('water_bulk',a.water_bulk)]:
            assert old_parameters[key]==value, 'Initial-guess preparation must have matching phase data.'
        old_field=Path('build/reference-model')/(a.preparation_initial_guess+'.e')
        assert old['bindings'][str(old_field)]==sha(old_field)
        assert old['library_sha256']==sha((Path(a.app).resolve().parent/'lib/libfour_phase_fracture-opt.so.0').resolve())
        prep['UserObjects']['initial_guess']=dict(type='SolutionUserObject',mesh=str(old_field.resolve()),system_variables="'ux uy d'",timestep='LATEST',nodal_variable_order='SECOND')
        source_bulk=old_parameters.get('bulk_subdomain',"'0'")
        prep['ICs']={name:dict(type='SolutionIC',variable=name,solution_uo='initial_guess',from_variable=name,from_subdomains=source_bulk,block=bulk) for name in ['ux','uy','d']}
        for variable in ['ux','uy']:
            prep['ICs'][variable+'_boundary']=dict(type='ConstantIC',variable=variable,boundary="'left right top bottom'",value=0)
        guess_parameters=dict(preparation_initial_guess_receipt_sha256=sha(old_receipt),preparation_initial_guess_exodus_sha256=sha(old_field),initial_guess_is_not_a_loading_history=True)
    prep_tail='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-11
  nl_max_its = 60
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'vinewtonrsls preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    prep_tail=prep_tail.replace('    order = FIFTH\n',f'    order = {a.quadrature_order}\n')
    prep_path=runtime/'prepare.i';prep_path.write_text(render(prep,prep_tail));app=Path(a.app).resolve()
    parameters=dict(vars(a),material_interface='one_solid_s_g_w',material=material,matched=False,freeze=False,
        condense_solid_velocity=True,point_trace='arithmetic',source_start_time=a.dt if a.source_start_time is None else a.source_start_time,gas_source_fraction=0.,
        viscosity_units='fixed_verification_units_not_a_validated_physical_opening_range',preparation='same_finite_material_uniform_pressure_and_saturation_equilibrium_before_fluid_inventory')
    parameters.update(mesh_parameters)
    parameters.update(guess_parameters)
    prepname=a.prepared_from or a.name+'-prepare';prepbase=Path('build/reference-model')/prepname
    if a.prepared_from:
        source_path=Path('validation/evidence/reference-model')/(prepname+'.json')
        source=json.loads(source_path.read_text())
        assert source['exit_code']==0 and source['parameters']['stage']=='mechanical_preparation'
        assert source['input_sha256']==sha(prep_path), 'Preparation input physics/mesh must match exactly.'
        assert source['library_sha256']==sha((app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve())
        assert source['bindings'][str(prepbase.with_suffix('.e'))]==sha(prepbase.with_suffix('.e'))
        parameters.update(preparation_receipt_sha256=sha(source_path),preparation_exodus_sha256=sha(prepbase.with_suffix('.e')))
    else:
        run(app,prep_path,prepbase,runtime,prepname,dict(parameters,stage='mechanical_preparation'))
    if a.prepare_only:return
    parts['UserObjects']['prepared_fields']=dict(type='SolutionUserObject',mesh=str(prepbase.with_suffix('.e').resolve()),system_variables="'ux uy d'",timestep='LATEST',nodal_variable_order='SECOND')
    parts['ICs']={name:dict(type='SolutionIC',variable=name,solution_uo='prepared_fields',from_variable=name,from_subdomains=bulk,block=bulk) for name in ['ux','uy','d']}
    # Boundary ICs are applied after domain SolutionICs. Preserve exact
    # essential data before old-state initialization and INITIAL output.
    for variable in ['ux','uy']:
        parts['ICs'][variable+'_boundary']=dict(type='ConstantIC',variable=variable,
            boundary="'left right top bottom'",value=0)
    parts['ICs']['d_starter']=dict(type='ConstantIC',variable='d',boundary='starter',value=1)
    path=runtime/'flow.i';path.write_text(render(parts,tail))
    run(app,path,Path('build/reference-model')/a.name,runtime,a.name,dict(parameters,stage='coupled_loading',prepared_from=prepname))


if __name__=='__main__':main()
