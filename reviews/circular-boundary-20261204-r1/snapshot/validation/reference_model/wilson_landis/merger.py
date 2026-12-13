"""Finite-law quarter-domain counterpart for Wilson–Landis Figures 8 and 9.

Natural-crack endpoints are inferred from the figure, not specified by its text.
The compressibility input records its assumed stress unit explicitly.
"""
from pathlib import Path
import argparse, csv, hashlib, json, os, re, subprocess, time
import numpy as np
from kgd import generate as generate_kgd
from input_file import block, section


def replace_section(text, title, objects):
    replacement = section(title, [block(n, p) for n, p in objects.items()])
    text, count = re.subn(r'^\['+title+r'\]\n.*?^\[\]\n', lambda match: replacement,
                          text, flags=re.M | re.S)
    assert count == 1, title
    return text


def generate(path, spacing=2., dt=.001, end=.01, exponent=8, compressibility_unit='Eprime', printed_trace=False,
             nl_rel_tol=None, nl_abs_tol=None, seed_half_width=None):
    p = generate_kgd(path, spacing=spacing, radius=80., exponent=exponent,
                     dt=dt, end=end, porosity=.1, biot=.45, line_search='basic', printed_trace=printed_trace)
    band = spacing/2 if seed_half_width is None else seed_half_width
    if not np.isfinite(band) or not 0 < band < 10:
        raise ValueError('Seed half-width must be finite, positive and below10.')
    viscosity = 5e-12*p['sigma0']
    pressure_unit = p['Eprime'] if compressibility_unit == 'Eprime' else p['sigma0']
    bulk = pressure_unit/.01364
    dx = [10., 30-band, 2*band, 40-band]
    dy = [band, 10-band, 30.]
    nx = [round(dx[0]/spacing), round(dx[1]/spacing), max(1,round(2*band/spacing)), round(dx[3]/spacing)]
    ny = [max(1,round(band/spacing)), round(dy[1]/spacing), round(dy[2]/spacing)]
    assert min(*nx, *ny) > 0
    mesh = {'domain':dict(type='CartesianMeshGenerator', dim=2, **{
        k:"'"+' '.join(map(str, v))+"'" for k, v in (('dx',dx), ('dy',dy), ('ix',nx), ('iy',ny))}),
        'quadratic':dict(type='ElementOrderConversionGenerator', input='domain', conversion_type='SECOND_ORDER'),
        'horizontal_seed':dict(type='BoundingBoxNodeSetGenerator', input='quadratic', new_boundary='horizontal_seed',
            bottom_left="'-1e-8 -1e-8 0'", top_right=f"'10.00000001 {band+1e-8} 0'"),
        'vertical_seed':dict(type='BoundingBoxNodeSetGenerator', input='horizontal_seed', new_boundary='vertical_seed',
            bottom_left=f"'{40-band-1e-8} -1e-8 0'", top_right=f"'{40+band+1e-8} 10.00000001 0'")}
    distance = f'h:=sqrt(max(x-10,0)^2+max(y-{band},0)^2); v:=sqrt(max(abs(x-40)-{band},0)^2+max(y-10,0)^2);'
    functions = {'starter':dict(type='ParsedFunction', expression=f"'{distance} exp(-min(h,v)/2)'"),
                 'source':dict(type='ConstantFunction', value=.25)}
    active = dict(type='ADReferenceDamageEnergy', displacements="'ux uy'", damage='d',
        pressure_w='pw', pressure_enrichment='pressure_cell', G="'.375 0'", K="'.625 0'",
        K_s=f"'{p['K_s']} 1'", reference_fraction="'.9 0'", reference_density="'1 1 1 1'",
        fluid_bulk=f"'0 {bulk}'", toughness=f"'{p['Gc']/.9} 0'", length="'2 2'", degradation_shape="'1.01 1.01'")
    text = path.read_text()
    for title, objects in (('Mesh',mesh), ('Functions',functions)):
        text = replace_section(text, title, objects)
    for name, params in (('active',active), ('stretch',dict(type='ADQ1ApparentViscosityStretch',
            displacement_x='ux', displacement_y='uy', use_vertex_reconstruction='true'))):
        text, count = re.subn(r'^  \['+name+r'\]\n.*?^  \[\]\n',
                              lambda match:block(name,params)+'\n', text, flags=re.M | re.S)
        assert count == 1, name
    text, count = re.subn(r'^    viscosity = .*$', f'    viscosity = {viscosity}', text, flags=re.M)
    assert count == 1
    text, count = re.subn(r'^    permeability = .*$', '    permeability = 1e-14', text, flags=re.M)
    assert count == 1
    source = {row:dict(type='ADReferenceEGPointVolumeInjection', variable=row,
        reference_mass_source='injection', density='fracture_intrinsic_density_w', reference_density=1)
        for row in ('pw','pressure_cell')}
    text = replace_section(text, 'DiracKernels', source)
    bcs = {v:dict(type='DirichletBC', variable=v, value=0,
                  boundary="'1 3'" if v in ('ux','qx') else "'0 2'") for v in ('ux','uy','qx','qy')}
    bcs['seed'] = dict(type='DirichletBC', variable='d', value=1, boundary="'horizontal_seed vertical_seed'")
    text = replace_section(text, 'BCs', bcs)
    posts = {'water_mass':dict(type='ADElementIntegralMaterialProperty', mat_prop='fracture_water_reference_mass'),
             'integral_pressure_cell':dict(type='ElementIntegralVariablePostprocessor', variable='pressure_cell',
                                          execute_on="'INITIAL LINEAR TIMESTEP_END'")}
    for name, field, point in (('pressure_continuous','pw',[0,0,0]), ('pressure_enrichment','pressure_cell',[0,0,0]),
            ('half_opening','uy',[0,band,0]), ('tip_damage','d',[10+spacing,0,0]),
            ('connection_damage','d',[25,0,0]), ('natural_tip_damage','d',[40,10+spacing,0])):
        posts[name] = dict(type='PointValue', variable=field, point="'"+' '.join(map(str,point))+"'")
    for params in posts.values():
        params.setdefault('execute_on', "'INITIAL TIMESTEP_END'")
    text = replace_section(text, 'Postprocessors', posts)
    path.write_text(text)
    p.update(regime='merger', initial_half_length=10., radius=80., height=40.,
        full_domain=[160.,80.], natural_crack_center=[40.,0.], natural_crack_half_length=10.,
        natural_geometry_authority='Natural centers and vertical endpoints inferred from journal Figure8; text supplies center-crack half-length10 and full domain160x80',
        viscosity=viscosity, permeability=1e-14, viscosity_rate_group=5e-12,
        water_bulk=bulk, compressibility_ratio=.01364, compressibility_stress_unit=compressibility_unit,
        compressibility_qualification='Caption cf/rho0 has inverse-stress units but gives no independent stress unit. This run records the chosen conversion; the alternate unit is a separate sensitivity case.',
        source_rate_basis='current_volume', source_quarter_rate=.25,
        boundary='Quarter rectangle; zero normal displacement and normal volume flux; tangential components natural',
        apparent_viscosity_geometry='source_Q1_vertex_reconstruction',
        degradation_exponent_authority='Selected comparison exponent; Figure8 caption does not specify n',
        starter_band_half_width=band,
        actual_x_widths=[w/n for w,n in zip(dx,nx)], actual_y_widths=[w/n for w,n in zip(dy,ny)],
        fluid='Single compressible water; gas and solid B absent',
        dimensionless_toughness=4*p['KIc']/(3*np.pi**2*p['Eprime']**3*viscosity)**.25)
    p.pop('printed_dimensionless_toughness', None)
    # The inherited KGD metadata assumes incompressible water. Keep mineral
    # storage separate and include the fluid EOS in the sealed tangent.
    fluid_storage = (1-p['reference_solid_fraction'])/bulk
    total_storage = p['reference_storage']+fluid_storage
    Ku = p['K']+p['intact_B']**2/total_storage
    nuu = (3*Ku-2*p['G'])/(2*(3*Ku+p['G']))
    Eu = 9*Ku*p['G']/(3*Ku+p['G'])
    p.update(fluid_reference_storage=fluid_storage, total_reference_storage=total_storage,
             undrained_bulk=Ku, undrained_nu=nuu, undrained_Eprime=Eu/(1-nuu**2))
    for key, value, default in [('nl_rel_tol', nl_rel_tol, '1e-8'), ('nl_abs_tol', nl_abs_tol, '1e-10')]:
        if value is not None:
            if not np.isfinite(value) or value <= 0:
                raise ValueError('Nonlinear tolerances must be finite and positive')
            old_line = f'  {key} = {default}'
            assert text.count(old_line) == 1
            text = text.replace(old_line, f'  {key} = {value:.17g}')
            p[key] = value
    path.write_text(text)
    return p


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='merger-preflight')
    parser.add_argument('--spacing', type=float, default=2.)
    parser.add_argument('--seed-half-width', type=float,
                        help='Hold the initial seed geometry fixed during mesh refinement; default spacing/2.')
    parser.add_argument('--dt', type=float, default=.001)
    parser.add_argument('--end', type=float, default=.01)
    parser.add_argument('--exponent', type=int, choices=[4,6,8], default=8)
    parser.add_argument('--ranks', type=int, choices=[1,2,4,8], default=1)
    parser.add_argument('--restart-from')
    parser.add_argument('--printed-trace', action='store_true')
    parser.add_argument('--nl-rel-tol', type=float)
    parser.add_argument('--nl-abs-tol', type=float)
    parser.add_argument('--compressibility-unit', choices=['Eprime','sigma0'], default='Eprime')
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    runtime, output = Path('.agent-runtime/reference-model/wilson-landis'), Path('build/reference-model/wilson-landis')
    path, base = runtime/(args.name+'.i'), output/args.name
    assert not (Path('validation/evidence/reference-model')/(args.name+'.json')).exists()
    p = generate(path, args.spacing, args.dt, args.end, args.exponent, args.compressibility_unit, args.printed_trace,
                 args.nl_rel_tol, args.nl_abs_tol, args.seed_half_width)
    if args.ranks > 1:
        p['mpi_ranks'] = args.ranks
    checkpoint_hashes = {}
    if args.restart_from:
        oldpath = Path('validation/evidence/reference-model')/(args.restart_from+'.json')
        old = json.loads(oldpath.read_text())
        assert old['exit_code'] == 0
        for key in ('regime','spacing','full_domain','natural_crack_center','natural_crack_half_length',
                    'initial_half_length','G','K','K_s','reference_solid_fraction','Gc','ell_s',
                    'darcy_exponent','viscosity','permeability','water_bulk','source_rate_basis',
                    'compressibility_stress_unit','source_quarter_rate','apparent_viscosity_geometry',
                    'starter_band_half_width','actual_x_widths','actual_y_widths'):
            assert p[key] == old['parameters'][key], key
        assert args.ranks == old['parameters'].get('mpi_ranks',1)
        assert p.get('printed_trace', False) == old['parameters'].get('printed_trace', False), 'Viscous trace convention cannot change during native restart'
        start = float(old['history'][-1]['time'])
        assert args.end > start
        directory = output/(args.restart_from+'_cp')
        step = max(int(f.name.split('-mesh')[0]) for f in directory.glob('*-mesh.cpa.gz'))
        checkpoint = (directory/f'{step:04d}').resolve()
        pieces = [Path(str(checkpoint)+'-mesh.cpa.gz'), *sorted(directory.glob(f'{step:04d}-restart-*.rd'))]
        assert len(pieces) == args.ranks+1
        files = sorted(f for part in pieces for f in ([part] if part.is_file() else part.rglob('*')) if f.is_file())
        assert files
        checkpoint_hashes = {str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
        text = path.read_text()
        text, count = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
            lambda match:section('Mesh',[f'  file = {checkpoint}-mesh.cpa.gz']),text,flags=re.M|re.S)
        assert count == 1
        text, count = re.subn(r'^\[ICs\]\n.*?^\[\]\n','',text,flags=re.M|re.S)
        assert count == 1
        text = text.replace('[Problem]\n',f'[Problem]\n  restart_file_base = {checkpoint}\n')
        text = text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {start:.17g}\n')
        path.write_text(text)
        p.update(restart_from=args.restart_from,restart_time=start,
                 restart_receipt_sha256=hashlib.sha256(oldpath.read_bytes()).hexdigest(),
                 restart_checkpoint_sha256=checkpoint_hashes)
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before, driver = (hashlib.sha256(q.read_bytes()).hexdigest() for q in (library, Path(__file__)))
    command = [str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)]
    env = dict(os.environ,LD_PRELOAD=str(library))
    if args.ranks > 1:
        command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--',
                   'mpiexec','--bind-to','none','-n',str(args.ranks),'env','LD_PRELOAD='+str(library)]+command
        env.pop('LD_PRELOAD',None)
    bindings = {}
    with (runtime/(args.name+'.log')).open('w') as log:
        child = subprocess.Popen(command, env=env, stdout=log,stderr=subprocess.STDOUT)
        (runtime/(args.name+'-handle.json')).write_text(json.dumps(dict(wrapper_pid=os.getpid(),launcher_pid=child.pid,ranks=args.ranks,command=command),indent=2)+'\n')
        deadline = time.monotonic()+45
        while child.poll() is None and len(bindings)<args.ranks and time.monotonic()<deadline:
            for line in subprocess.check_output(['ps','-eo','pid,args'],text=True).splitlines():
                fields = line.strip().split(None,1)
                if len(fields)!=2 or not fields[1].startswith(str(app)) or 'Outputs/file_base='+str(base) not in fields[1]:
                    continue
                try:
                    loaded = [s.split()[-1] for s in Path('/proc',fields[0],'maps').read_text().splitlines() if 'libfour_phase_fracture-opt' in s]
                except FileNotFoundError:
                    continue
                if loaded:
                    assert all(Path(s).resolve()==library.resolve() for s in loaded)
                    bindings[fields[0]]=sorted(set(loaded))
            time.sleep(.1)
        result = child.wait()
    rows = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    receipt = dict(scope='Finite-law single-water merging-crack counterpart with prescribed current volume injection; geometry, exponent and compressibility-unit assumptions are explicit; no figure agreement claim',
        parameters=p, exit_code=result, history=rows, input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        library_sha256=before, library_unchanged_during_run=before==hashlib.sha256(library.read_bytes()).hexdigest(),
        app_sha256=hashlib.sha256(app.read_bytes()).hexdigest(), driver_sha256=driver,
        driver_unchanged_during_run=driver==hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        rank_library_bindings=bindings,all_rank_library_bindings_validated=len(bindings)==args.ranks)
    if checkpoint_hashes:
        receipt['source_checkpoint_unchanged'] = all(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in checkpoint_hashes.items())
    Path('validation/evidence/reference-model',args.name+'.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Merger preflight',result,rows[-1]['time'] if rows else None,flush=True)
    assert result == 0


if __name__ == '__main__':
    main()
