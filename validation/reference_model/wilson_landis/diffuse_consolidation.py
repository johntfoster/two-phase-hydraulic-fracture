"""Diffuse permeable surface with the finite solid law and parent EG pressure.

The prescribed profile d=exp(-X/2ell0) represents the right half of a crack.
The eliminated reservoir transmits total traction -p0 n at the fully damaged
surface; this is not an independently prescribed solid effective traction.
The listed Biot storage is matched with compressible water as in the explicit
surface fixture. The source caption's incompatible incompressibility remains
an explicitly recorded parameter difference.
"""
from pathlib import Path
from types import SimpleNamespace
import argparse, csv, hashlib, json, os, re, subprocess, sys
import numpy as np
from netCDF4 import Dataset,chartostring
from scipy.optimize import root

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from model import Data, evaluate
from consolidation import generate as explicit_generate, reference


def rewrite(text, name, replacement):
    result, count = re.subn(r'^\['+name+r'\]\n.*?^\[\]\n',
                            lambda match: replacement, text, flags=re.M | re.S)
    assert count == 1, (name, count)
    return result


def generate(path, cells=400, steps=80, p0=1e-4, exponent=4, permeability=1.):
    p = explicit_generate(path, cells, steps, p0)
    L = p['L']
    x = np.linspace(0, L, 2*cells+1)
    stretches, pressures = np.empty_like(x), np.empty_like(x)
    data = Data(G=np.array([1., 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['Ks'], 1.]), phi0=np.array([.9, 0.]),
                rho0=np.ones(4), fluid_bulk=np.array([0., p['Kfluid']]),
                Gc=np.zeros(2), capillary_offset=0, capillary_curvature=0)
    guess = np.array([(p['initial_stretch']-1)/p0, p['initial_pressure']/p0])
    residuals = []
    for i, X in enumerate(x):
        if X > 40:
            stretches[i], pressures[i] = p['initial_stretch'], p['initial_pressure']
            continue
        damage = np.exp(-X/2)

        def residual(z):
            F = np.diag([1+p0*z[0], 1., 1.])
            pressure = p0*z[1]
            h = 1e-6
            perturb = np.diag([h, 0., 0.])
            plus = evaluate(F+perturb, damage, np.zeros(3), pressure, 0., data)
            minus = evaluate(F-perturb, damage, np.zeros(3), pressure, 0., data)
            mass = evaluate(F, damage, np.zeros(3), pressure, 0., data)['masses'][1]
            stress = (plus['potential']-minus['potential'])/(2*h)
            return np.array([stress+p0, mass-.1])/p0

        sol = root(residual, guess, tol=1e-8)
        defect = float(np.max(abs(residual(sol.x)))*p0)
        assert defect < 1e-9, (X, sol.message, defect)
        guess = sol.x
        stretches[i], pressures[i] = 1+p0*sol.x[0], p0*sol.x[1]
        residuals.append(defect)
    # Integrate the independently equilibrated undrained strain from u(L)=0.
    integral = np.r_[0., np.cumsum(np.diff(x)*(.5*(stretches[1:]+stretches[:-1])-1))]
    displacement = integral-integral[-1]
    values = lambda a: "'"+' '.join(f'{v:.17g}' for v in a)+"'"
    functions = {
        'initial_u': {'type': 'PiecewiseLinear', 'axis': 'x', 'x': values(x), 'y': values(displacement)},
        'initial_p': {'type': 'PiecewiseLinear', 'axis': 'x', 'x': values(x), 'y': values(pressures)},
        'damage_profile': {'type': 'ParsedFunction', 'expression': "'exp(-x/2)'"},
        'load': {'type': 'ConstantFunction', 'value': p0}}
    text = rewrite(path.read_text(), 'Functions', section('Functions', [block(k, v) for k, v in functions.items()]))
    text = text.replace('[ICs]\n', '[ICs]\n'+block('pressure_initial', {
        'type': 'FunctionIC', 'variable': 'pw', 'function': 'initial_p'})+'\n'+block('prescribed_damage', {
        'type': 'FunctionIC', 'variable': 'damage', 'function': 'damage_profile'})+'\n')
    text = re.sub(r'^    initial_condition = .*\n', '', text, flags=re.M)
    materials = re.search(r'^\[Materials\]\n.*?^\[\]\n', text, flags=re.M | re.S).group()
    materials = materials.replace('  [flow]\n', '  [flow]\n'+
        f'    brinkman_shear = wilson_landis_flux_gradient\n    wilson_landis_drag_exponent = {exponent}\n')
    transport = block('transport', {
        'type': 'ReferenceEGLegacyFluxTransport', 'prefix': 'eg_w',
        'density': 'fracture_intrinsic_density_w', 'porosity': 'fracture_water_fraction',
        'negative_volume_flux': 'fracture_volume_gradient_w',
        'drag_coefficient': 'fracture_flow_drag_coefficient_w',
        'shear_coefficient': 'fracture_flow_shear_coefficient_w',
        'log_mobility_sensitivity': 'log_sensitivity'})
    materials, count = re.subn(r'^  \[transport\]\n.*?^  \[\]', lambda match: transport,
                              materials, flags=re.M | re.S)
    assert count == 1
    materials=materials.replace('    viscosity = 1\n',f'    viscosity = {permeability:g}\n').replace('    permeability = 1\n',f'    permeability = {permeability:g}\n')
    text = rewrite(text, 'Materials', materials)
    path.write_text(text)
    return dict(p, permeability=permeability,viscosity=permeability,prescribed_damage='exp(-X/(2 ell0))', ell0=1., darcy_exponent=exponent,
                reference_mesh_width=L/cells,
                initial_undrained_profile='local traction and fixed water mass, integrated strain; interpolation error decreases with mesh refinement',
                maximum_local_initial_equilibrium_defect=max(residuals),
                initial_diffuse_surface_displacement=float(displacement[0]),
                interface='condensed reservoir at fully damaged left trace; total pressure traction and EG reservoir mass flux',
                flow='named Wilson-Landis shear, unscaled viscosity; comparison exponent is recorded explicitly',
                initial_profile={'x':x.tolist(),'displacement':displacement.tolist(),'pressure':pressures.tolist()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--analyze-only',action='store_true')
    parser.add_argument('--cells', type=int, default=400)
    parser.add_argument('--steps', type=int, default=80)
    parser.add_argument('--permeability', type=float, default=1.)
    parser.add_argument('--exponent', type=int, default=4)
    args = parser.parse_args()
    assert args.permeability>0
    name = f'consolidation-eg-diffuse-n{args.cells}-t{args.steps}-gD{args.exponent}-spatialIC'
    if args.permeability!=1:name+='-kappa'+f'{args.permeability:g}'.replace('.','p').replace('-','m')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    output = Path('build/reference-model/wilson-landis')
    path, base = runtime/(name+'.i'), output/name
    p = generate(path, args.cells, args.steps, exponent=args.exponent,permeability=args.permeability)
    app = Path('moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    library_hash = hashlib.sha256(library.read_bytes()).hexdigest()
    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if args.analyze_only:
        original=json.loads(Path('validation/evidence/reference-model',name+'.json').read_text())
        assert original['exit_code']==0 and original['input_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
        assert library_hash==original['library_sha256']
        source_hash=original['driver_sha256']
        result=SimpleNamespace(returncode=original['exit_code'])
    else:
        with (runtime/(name+'.log')).open('w') as log:
            result = subprocess.run([str(app), '--n-threads=1', '-i', str(path),
                                     'Outputs/file_base='+str(base)],
                                    env=dict(os.environ, LD_PRELOAD=str(library)),
                                    stdout=log, stderr=subprocess.STDOUT)
    rows = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    records = []
    for row in rows:
        t = float(row['time'])
        if not t:
            continue
        tau = p['diffusivity']*t/(4*p['L']**2)
        uref, pref = reference(tau, p)
        u = float(row['surface_displacement'])/(p['pressure_load']*p['L']/(p['Ku']+4/3))
        pressure = float(row['pressure_right'])/p['pressure_load']
        records.append(dict(tau=tau, settlement=u, pressure=pressure,
                            reference_settlement=uref, reference_pressure=pref,
                            settlement_error=abs(u-uref), pressure_error=abs(pressure-pref)))
    receipt = dict(scope='Finite-solid diffuse-surface consolidation with prescribed damage and centered EG pressure; condensed reservoir and explicitly compressible water',
                   parameters=p, exit_code=result.returncode, history=rows, records=records,
                   input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                   library_sha256=library_hash, library_unchanged_during_run=library_hash==hashlib.sha256(library.read_bytes()).hexdigest(),
                   app_sha256=hashlib.sha256(app.read_bytes()).hexdigest(), driver_sha256=source_hash,
                   driver_unchanged_during_run=original['driver_unchanged_during_run'] if args.analyze_only else source_hash==hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   analysis_driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    if len(rows)>1:
        times = np.array([float(r['time']) for r in rows])
        mass = np.array([float(r['water_mass']) for r in rows])
        outflow = np.array([float(r['water_outflow']) for r in rows])
        receipt['maximum_global_water_mass_defect'] = float(np.max(abs(mass[1:]-mass[0]+np.cumsum(np.diff(times)*outflow[1:]))))
    if rows:
        with Dataset(base.with_suffix('.e')) as mesh:
            names=list(chartostring(mesh['name_nod_var'][:]));coordinates=np.asarray(mesh['coordx'][:])
            initial={v:np.asarray(mesh[f'vals_nod_var{names.index(v)+1}'][0]) for v in ('u','pw','damage')}
        profile=p['initial_profile'];grid=np.array(profile['x'])
        # FunctionIC fixes endpoint values and projects the Q2 interior
        # coefficient with the configured three-point Gauss rule. A tabulated
        # piecewise linear function has a kink at the cell midpoint.
        initial_u=np.array(profile['displacement']);projected=initial_u.copy()
        points,weights=np.polynomial.legendre.leggauss(3)
        left=points*(points-1)/2;middle=1-points**2;right=points*(points+1)/2
        for i in range(args.cells):
            samples=np.interp((grid[2*i]+grid[2*i+2])/2+points*(grid[2*i+2]-grid[2*i])/2,grid,initial_u)
            projected[2*i+1]=np.sum(weights*middle*(samples-left*initial_u[2*i]-right*initial_u[2*i+2]))/np.sum(weights*middle**2)
        expected={'u':np.interp(coordinates,grid,projected),
                  'pw':np.interp(coordinates,grid[::2],np.array(profile['pressure'])[::2]),
                  'damage':np.interp(coordinates,grid[::2],np.exp(-grid[::2]/2))}
        defects={v:float(np.max(abs(initial[v]-expected[v]))) for v in initial}
        receipt['initial_displacement_projection']='fixed endpoint Q2 projection with the configured three-point Gauss rule'
        receipt['initial_field_defects']=defects
        receipt['initial_field_check_passed']=max(defects.values())<1e-12
    Path('validation/evidence/reference-model', name+'.json').write_text(json.dumps(receipt, indent=2)+'\n')
    assert receipt.get('initial_field_check_passed',False), receipt.get('initial_field_defects')
    assert result.returncode == 0, runtime/(name+'.log')
    assert receipt['maximum_global_water_mass_defect'] < 1e-7
    print('Completed diffuse consolidation', name, 'maximum series differences',
          max(r['settlement_error'] for r in records), max(r['pressure_error'] for r in records))


if __name__ == '__main__':
    main()
