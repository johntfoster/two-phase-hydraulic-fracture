"""One-solid circular KGD preparation and conservative single-water loading.

The finite material and source-matched shear are inherited from kgd.py.
The selected linear exterior state is explicit; circular geometry alone does
not establish source agreement. New phase/work audits are required.
"""
from pathlib import Path
import argparse
import copy
import csv
import hashlib
import json
import os
import re
import subprocess
import time

import numpy as np

from kgd import generate as square_generate
from input_file import block, section
from rectangular_circular_mesh import quarter_disk


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render(parts, tail):
    return ('[Problem]\n  type = FractureProblem\n'
            '  recover_function_domain_errors = true\n[]\n'+
            ''.join(section(title, [block(name, values) for name, values in entries.items()])
                    for title, entries in parts.items() if entries)+tail)


def decks(runtime, args):
    eta=getattr(args,'opening_scale',1.)
    if not np.isfinite(eta) or not 0<eta<=1:
        raise ValueError('Require 0 < opening scale <= 1.')
    time_scale=eta**-3
    physical_dt=args.dt*time_scale
    physical_end=args.end*time_scale
    mesh = runtime/'disk.msh'
    width, height = args.half_width, 4.
    nx, ny = round(width/args.spacing), round(height/args.spacing)
    if abs(nx*args.spacing-width)>1e-12 or abs(ny*args.spacing-height)>1e-12:
        raise ValueError('Core rectangle must contain integer spacings.')
    points, cells, boundary = quarter_disk(mesh, width, height, args.radius,
                                           nx, ny, args.radial_cells)
    parts = {}
    template = runtime/'square-template.i'
    parameters = square_generate(template, regime=args.regime, spacing=args.spacing,
        radius=args.radius, exponent=getattr(args,'darcy_exponent',8), dt=physical_dt, end=physical_end, porosity=args.porosity,
        biot=args.biot, aperture_estimator='corner', printed_trace=True,
        recover_function_domain_errors=True, components=parts)
    tail = template.read_text().split('[Executioner]\n', 1)[1]
    tail = '[Executioner]\n'+tail
    parameters.update(opening_scale=eta,time_scale=time_scale,
        comparison_dt=args.dt,comparison_end=args.end,
        comparison_Gc=parameters['Gc'],comparison_Q=parameters['Q_full_per_unit_height'],
        comparison_permeability=args.permeability)
    parameters['Gc']*=eta**2
    parameters['sigma0']*=eta
    parameters['KIc']*=eta
    parameters['printed_sqrt_toughness_ratio']*=eta
    parameters['Q_full_per_unit_height']*=eta**4
    parameters['source_quarter_rate']*=eta**4
    parameters['viscosity_rate_group']*=eta**3
    parameters['permeability']=args.permeability*eta**3
    parameters['cutoff_stretch']=1+eta*(parameters['cutoff_stretch']-1)
    tail=tail.replace('  nl_abs_tol = 1e-10\n',f'  nl_abs_tol = {args.nl_abs_tol}\n')
    tail=tail.replace('  nl_rel_tol = 1e-8\n',f'  nl_rel_tol = {args.nl_rel_tol}\n')
    if args.time_stepper=='adaptive':
        if args.dtmax is None or args.dtmax<args.dt:
            raise ValueError('Adaptive startup requires dtmax >= initial dt.')
        tail=tail.replace(f'  dt = {physical_dt}\n','')
        tail=tail.replace('[Executioner]\n',f'[Executioner]\n  dtmax = {args.dtmax*time_scale}\n',1)
        tail=tail.replace('  [Quadrature]\n',f'''  [TimeStepper]
    type = IterationAdaptiveDT
    dt = {physical_dt}
    optimal_iterations = 8
    iteration_window = 2
    growth_factor = 1.2
    cutback_factor = 0.5
  []
  [Quadrature]
''',1)
    modal_orders = {2:'FIFTH', 4:'NINTH', 8:'SEVENTEENTH'}
    parts['Mesh'] = dict(
        disk=dict(type='FileMeshGenerator', file=str(mesh.resolve())),
        starter=dict(type='BoundingBoxNodeSetGenerator', input='disk', new_boundary='starter',
                     bottom_left="'-1e-9 -1e-9 0'", top_right="'5.000000001 1e-9 0'"),
        faces=dict(type='LowerDBlockFromSidesetGenerator', input='starter',
                   sidesets="'outer'", new_block_id=10,
                   new_block_name='BOUNDARY_SIDE_LOWERD_SUBDOMAIN_NORMAL_FLOW'))
    for title in ['Variables', 'AuxVariables', 'Materials', 'Kernels', 'DGKernels',
                  'AuxKernels', 'Postprocessors']:
        for name, values in parts[title].items():
            if values.get('family')=='SCALAR' or values.get('type') in ['ScalarVariable','PointValue']:
                continue
            values['block'] = 'domain'
    parts['Variables']['amplitudes'] = dict(family='SCALAR', order=modal_orders[args.modes])
    parts['Variables']['normal_reaction_w'] = dict(family='MONOMIAL', order='CONSTANT', block=10)
    parts['Materials']['boundary_marker'] = dict(type='GenericConstantMaterial', block=10,
        prop_names='unused_boundary_marker', prop_values=0)
    parts['AuxVariables']['cell_h'] = dict(family='MONOMIAL', order='CONSTANT', block='domain')
    parts['AuxKernels']['cell_h'] = dict(type='ElementLengthAux', variable='cell_h',
        block='domain', method='min', execute_on='INITIAL')
    parts['Functions']['starter']['expression'] = "'exp(-sqrt(max(x-5,0)^2+y*y)/2)'"
    parts['Functions']['source']['value']=parameters['source_quarter_rate']
    parts['Materials']['active']['toughness']=str(parameters['Gc']/parameters['reference_solid_fraction'])
    parts['Materials']['flow']['permeability'] = parameters['permeability']
    parts['Materials']['flow']['minimum_open_stretch'] = parameters['cutoff_stretch']
    Kext = parameters['K'] if args.exterior_bulk=='drained' else parameters['undrained_bulk']
    parts['UserObjects']['exterior'] = dict(type='QuarterCircleExteriorData', G=parameters['G'],
        K=Kext, radius=args.radius, modes=args.modes)
    bcs = parts['BCs']
    for name in ['outer_x', 'outer_y', 'qx', 'qy']:
        del bcs[name]
    bcs['symmetry_x']['boundary']='symmetry_x'
    bcs['symmetry_y']['boundary']='symmetry_y'
    # Straight symmetry faces retain their exact Cartesian normal condition.
    bcs['qx_symmetry'] = dict(type='DirichletBC', variable='qx', boundary='symmetry_x', value=0)
    bcs['qy_symmetry'] = dict(type='DirichletBC', variable='qy', boundary='symmetry_y', value=0)
    for component, (u, q) in enumerate(zip(['ux', 'uy'], ['qx', 'qy'])):
        bcs['exterior_'+u] = dict(type='ADQuarterCircleExterior', variable=u, component=component,
                                 boundary='outer', amplitudes='amplitudes', exterior='exterior')
        bcs['normal_'+q] = dict(type='ADPhaseNoNormalFlow', variable=q, component=component,
            boundary='outer', multiplier='normal_reaction_w', pressure='fracture_pressure_w',
            relative_volume_flux_form='true', negative_volume_flux='fracture_volume_gradient_w')
    parts['ScalarKernels']['exterior'] = dict(type='ADQuarterCircleExteriorModes',
                                            variable='amplitudes', exterior='exterior')
    post = parts['Postprocessors']
    del post['half_opening']
    post['upper_displacement_probe'] = dict(type='PointValue', variable='uy',
        point="'0 2 0'", execute_on="'INITIAL TIMESTEP_END'")
    for i in range(2*args.modes+1):
        post['modal_'+str(i)] = dict(type='ScalarVariable', variable='amplitudes',
                                   component=i, execute_on="'INITIAL TIMESTEP_END'")
    parameters.update(boundary='circular linear elastic modal exterior; face-mean impermeable outer fluid boundary',
        exterior_state=args.exterior_bulk, exterior_G=parameters['G'], exterior_K=Kext,
        exterior_pressure_perturbation=0., remote_total_stress=0., modes=args.modes,
        starter_band_half_width=0., starter='zero-width damaged line; equilibrated before fluid initialization',
        core_half_width=width, core_height=height,
        radial_cells=args.radial_cells, bulk_cells=len(cells), exterior_faces=sum(b[0]==4 for b in boundary),
        upper_displacement_probe_point=[0.,2.], figure_reproduction=False)
    parameters.update(nl_abs_tol=args.nl_abs_tol,nl_rel_tol=args.nl_rel_tol)
    if args.time_stepper=='adaptive':
        parameters.update(time_stepper='IterationAdaptiveDT',initial_dt=physical_dt,dtmax=args.dtmax*time_scale,
                          optimal_iterations=8,iteration_window=2,growth_factor=1.2,cutback_factor=.5)
    if eta!=1:
        row_scales={v:eta**-1 for v in ['ux','uy','qx','qy','amplitudes','pressure_gauge']}
        row_scales.update(d=eta**-2,pw=eta**-4,pressure_cell=eta**-4,normal_reaction_w=eta**-4)
        for variable,value in row_scales.items():
            parts['Variables'][variable]['scaling']=value
        parameters['residual_row_scaling']=row_scales
        for variable in ['ux','uy']:
            parts['Dampers'][variable]['max_increment']*=eta
    prep = copy.deepcopy(parts)
    prep['Mesh'].pop('faces')
    prep['Variables'] = {v:parts['Variables'][v] for v in ['ux', 'uy', 'd', 'amplitudes']}
    prep['AuxVariables'] = dict(pw=dict(block='domain'), bounds_dummy=dict(block='domain'))
    prep['Materials'] = dict(active=parts['Materials']['active'])
    prep['Materials']['active'] = copy.deepcopy(prep['Materials']['active'])
    prep['Materials']['active'].pop('pressure_enrichment')
    prep['Kernels'] = {v:copy.deepcopy(parts['Kernels'][v]) for v in ['ux', 'uy']}
    for values in prep['Kernels'].values():
        values['fluid_phases'] = "''"
    prep['Kernels']['damage'] = parts['Kernels']['damage']
    prep['Bounds'] = copy.deepcopy(parts['Bounds'])
    prep['Bounds']['lower'].update(type='ConstantBounds', bound_value=0)
    prep['BCs'] = {n:v for n,v in bcs.items() if n in [
        'symmetry_x','symmetry_y','starter','exterior_ux','exterior_uy']}
    prep['UserObjects'] = dict(exterior=parts['UserObjects']['exterior'])
    prep['Postprocessors'] = {n:v for n,v in post.items() if n.startswith('modal_')}
    prep['Postprocessors']['energy'] = dict(type='ADElementIntegralMaterialProperty',
        block='domain', mat_prop='fracture_reference_energy', execute_on="'INITIAL TIMESTEP_END'")
    prep['ScalarKernels'] = dict(exterior=parts['ScalarKernels']['exterior'])
    for title in ['DGKernels','DiracKernels','AuxKernels']:
        prep[title] = {}
    prep_tail = '''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-10
  nl_max_its = 60
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -snes_linesearch_type'
  petsc_options_value = 'vinewtonrsls preonly lu mumps bt'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    (runtime/'prepare.i').write_text(render(prep, prep_tail))
    return parts, tail, parameters


def run_stage(app, deck, base, runtime, name, parameters):
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    before = sha(library)
    command = [str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    env = dict(os.environ, LD_PRELOAD=str(library), OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    observed = {}
    with (runtime/(name+'.log')).open('w') as log:
        child = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
        (runtime/(name+'-handle.json')).write_text(json.dumps(dict(pid=child.pid,command=command),indent=2)+'\n')
        while child.poll() is None:
            proc = Path('/proc')/str(child.pid)
            try:
                loaded = {str(Path(line.split()[-1]).resolve()) for line in (proc/'maps').read_text().splitlines()
                          if 'libfour_phase_fracture' in line}
                if loaded and not observed:
                    observed = dict(pid=child.pid,birth_ticks=int((proc/'stat').read_text().split()[21]),
                                    libraries={p:sha(p) for p in loaded})
            except (FileNotFoundError, ProcessLookupError):
                pass
            time.sleep(.1)
    paths = [Path(__file__), Path(__file__).with_name('kgd.py'),
             Path(__file__).with_name('rectangular_circular_mesh.py'), deck,
             runtime/'disk.msh', runtime/(name+'.log'), app, library]
    paths += [base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists()]
    rows = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    receipt = dict(scope=__doc__, parameters=parameters, exit_code=child.returncode,
        history=rows, observed_process=observed, library_sha256=before,
        library_unchanged=sha(library)==before,
        bindings={str(p):sha(p) for p in paths},
        full_phase_work_and_exterior_audits_complete=False, figure_reproduction=False)
    path = Path('validation/evidence/reference-model')/(name+'.json')
    assert not path.exists()
    path.write_text(json.dumps(receipt,indent=2)+'\n')
    print(path, 'exit',child.returncode,flush=True)
    if child.returncode or not observed or set(observed['libraries'].values())!={before}:
        raise RuntimeError('Preserve failed stage: '+str(path))
    assert sha(library)==before
    return receipt


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',required=True)
    p.add_argument('--spacing',type=float,default=.5)
    p.add_argument('--radius',type=float,default=30.)
    p.add_argument('--half-width',type=float,default=9.)
    p.add_argument('--radial-cells',type=int,default=12)
    p.add_argument('--modes',type=int,choices=[2,4,8],default=4)
    p.add_argument('--darcy-exponent',type=int,choices=[4,6,8],default=8,help='Published benchmark g_D=(1-d)^m; independent of exterior modes.')
    p.add_argument('--porosity',type=float,default=.001)
    p.add_argument('--biot',type=float,default=.01)
    p.add_argument('--permeability',type=float,default=1e-12)
    p.add_argument('--exterior-bulk',choices=['drained','undrained'],default='drained')
    p.add_argument('--regime',choices=['viscosity','toughness'],default='viscosity')
    p.add_argument('--dt',type=float,default=1e-5)
    p.add_argument('--end',type=float,default=2e-5)
    p.add_argument('--nl-abs-tol',type=float,default=1e-10)
    p.add_argument('--nl-rel-tol',type=float,default=1e-8)
    p.add_argument('--time-stepper',choices=['constant','adaptive'],default='constant')
    p.add_argument('--dtmax',type=float)
    p.add_argument('--opening-scale',type=float,default=1.,help='Fixed-physical-viscosity hydraulic family; dt and end are comparison times.')
    p.add_argument('--prepared-from',help='Reuse a verified identical-mesh, identical-material zero-pressure preparation.')
    p.add_argument('--restart-from',help='Restore a completed identical-physics native checkpoint.')
    p.add_argument('--app',default='.agent-runtime/one-solid-coupled-flow-cohort-r1/moose_app/four_phase_fracture-opt')
    a=p.parse_args()
    if a.prepared_from and a.restart_from:
        raise ValueError('Choose initial preparation or native restart.')
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name
    out=Path('build/reference-model/wilson-landis')
    for name in [a.name,a.name+'-prepare']:
        assert not (out/(name+'.e')).exists()
        assert not Path('validation/evidence/reference-model',name+'.json').exists()
    assert not runtime.exists() and a.dt>0 and a.end>=a.dt and a.permeability>0
    runtime.mkdir(parents=True)
    parts,tail,parameters=decks(runtime,a)
    app=Path(a.app).resolve()
    if a.restart_from:
        parent_path=Path('validation/evidence/reference-model',a.restart_from+'.json')
        parent=json.loads(parent_path.read_text())
        assert parent['exit_code']==0 and parent['parameters']['stage']=='coupled_loading'
        old=parent['parameters']
        for key in ['regime','G','K','K_s','reference_solid_fraction','Gc','ell_s','radius','spacing',
                    'modes','core_half_width','core_height','radial_cells','exterior_G','exterior_K',
                    'permeability','viscosity','cutoff_stretch','darcy_exponent','printed_trace',
                    'apparent_viscosity_geometry','source_quarter_rate']:
            assert parameters[key]==old[key],key
        selected='IterationAdaptiveDT' if a.time_stepper=='adaptive' else 'constant'
        assert old.get('time_stepper','constant')==selected,'Retain the native timestepper type.'
        if a.time_stepper=='adaptive':
            assert parameters['dtmax']==old['dtmax'] and parameters['initial_dt']==old['initial_dt']
        assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==parent['library_sha256']
        original_mesh=next(Path(p) for p in parent['bindings'] if p.endswith('/disk.msh'))
        assert sha(original_mesh)==parent['bindings'][str(original_mesh)]==sha(runtime/'disk.msh')
        start=float(parent['history'][-1]['time']);assert parameters['end']>start
        directory=out/(a.restart_from+'_cp')
        step=max(int(p.name.split('-mesh')[0]) for p in directory.glob('*-mesh.cpa.gz'))
        checkpoint=(directory/f'{step:04d}').resolve()
        pieces=[Path(str(checkpoint)+'-mesh.cpa.gz'),*directory.glob(f'{step:04d}-restart-*.rd')]
        assert len(pieces)==2,'Current circular driver is serial.'
        files=sorted(p for piece in pieces for p in ([piece] if piece.is_file() else piece.rglob('*')) if p.is_file())
        hashes={str(p):sha(p) for p in files};assert hashes
        parts['ICs']={}
        text=render(parts,tail)
        text,count=re.subn(r'^\[Mesh\]\n.*?^\[\]\n',f'[Mesh]\n  file = {checkpoint}-mesh.cpa.gz\n[]\n',text,flags=re.M|re.S)
        assert count==1
        text=text.replace('[Problem]\n',f'[Problem]\n  restart_file_base = {checkpoint}\n',1)
        text=text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {start:.17g}\n',1)
        (runtime/'flow.i').write_text(text)
        parameters.update(stage='coupled_loading',prepared_case=old['prepared_case'],
            restart_from=a.restart_from,restart_time=start,parent_receipt_sha256=sha(parent_path),
            native_checkpoint_sha256=hashes,initialization='native_material_and_variable_history')
        run_stage(app,runtime/'flow.i',out/a.name,runtime,a.name,parameters)
        assert all(sha(p)==h for p,h in hashes.items()),'Parent checkpoint changed.'
        return
    prepared_name=a.prepared_from or a.name+'-prepare'
    prepared=out/prepared_name
    if a.prepared_from:
        parent_path=Path('validation/evidence/reference-model',prepared_name+'.json')
        prep=json.loads(parent_path.read_text())
        assert prep['exit_code']==0 and prep['parameters']['stage']=='mechanical_preparation'
        for key in ['G','K','K_s','reference_solid_fraction','Gc','ell_s','radius','spacing',
                    'modes','core_half_width','core_height','radial_cells','exterior_G','exterior_K']:
            assert parameters[key]==prep['parameters'][key],key
        original_mesh=next(Path(p) for p in prep['bindings'] if p.endswith('/disk.msh'))
        assert sha(original_mesh)==prep['bindings'][str(original_mesh)]==sha(runtime/'disk.msh')
        assert sha(prepared.with_suffix('.e'))==prep['bindings'][str(prepared.with_suffix('.e'))]
        assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==prep['library_sha256']
    else:
        prep=run_stage(app,runtime/'prepare.i',prepared,runtime,prepared_name,dict(parameters,stage='mechanical_preparation'))
    last=prep['history'][-1]
    parts['UserObjects']['prepared_fields']=dict(type='SolutionUserObject',mesh=str(prepared.with_suffix('.e').resolve()),
        system_variables="'ux uy d'",timestep='LATEST',nodal_variable_order='SECOND')
    parts['ICs']={v:dict(type='SolutionIC',variable=v,solution_uo='prepared_fields',from_variable=v,
                       block='domain',from_subdomains='domain')
                   for v in ['ux','uy','d']}
    parts['ICs']['amplitudes']=dict(type='ScalarComponentIC',variable='amplitudes',
        values="'"+' '.join(last['modal_'+str(i)] for i in range(2*a.modes+1))+"'")
    (runtime/'flow.i').write_text(render(parts,tail))
    parameters.update(stage='coupled_loading',prepared_case=prepared_name,
                      prepared_exodus_sha256=sha(prepared.with_suffix('.e')))
    run_stage(app,runtime/'flow.i',out/a.name,runtime,a.name,parameters)


if __name__=='__main__':
    main()
