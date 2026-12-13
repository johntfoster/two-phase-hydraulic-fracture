"""Point-volume source: mass conversion, AD tangent and closed-box inventory.

The physical box holds the skeleton fixed and uses large mineral bulk moduli.
An independent rigid-grain backward-Euler solution supplies its reference.
The constant-density operator fixture separately checks mass-source equivalence.
"""
from pathlib import Path
import argparse, csv, hashlib, json, os, re, subprocess
import numpy as np
from netCDF4 import Dataset, chartostring
from input_file import block, section


def generate(path, physical, volume):
    variables = {'pw': {'initial_condition': 0 if physical else 1},
                 'cell': {'family': 'MONOMIAL', 'order': 'CONSTANT'},
                 'gauge': {'family': 'SCALAR', 'order': 'FIRST'}}
    aux = {v: {'order': 'SECOND'} for v in ('ux', 'uy', 'qx', 'qy')}
    aux['damage'] = {}
    materials = {}
    kernels = {}
    if physical:
        materials['active'] = dict(type='ADReferenceDamageEnergy', displacements="'ux uy'",
            damage='damage', pressure_w='pw', pressure_enrichment='cell',
            G="'.45 .30'", K="'.90 .60'", K_s="'1e14 1e14'",
            reference_fraction="'.45 .30'", reference_density="'2 2 1 2'",
            fluid_bulk="'0 10'", toughness="'.04 .06'", length="'.6 .8'",
            degradation_shape="'1.01 1.01'")
        density = 'fracture_intrinsic_density_w'
        materials['flow'] = dict(type='ADFractureFluidBalance', phase='w',
            velocity="'qx qy'", solid_velocity="'ux uy'", damage='damage',
            mass_property='fracture_water_reference_mass', fraction_property='fracture_water_fraction',
            fraction_gradient_property='fracture_water_fraction_gradient', pressure_property='fracture_pressure_w',
            viscosity=1, permeability=1, relative_volume_flux_form='true', include_inertia='false')
        for row in ('pw', 'cell'):
            kernels[row] = dict(type='ADFractureWeakBalance', variable=row,
                                local='fracture_water_mass_rate')
        mass = 'fracture_water_reference_mass'
    else:
        density, mass = 'density', 'mass'
        materials['density'] = dict(type='ADGenericConstantMaterial',
                                   prop_names=density, prop_values=2)
        materials['mass'] = dict(type='ADParsedMaterial', property_name=mass,
                                coupled_variables="'pw cell'", expression="'pw+cell'")
        for row, other in (('pw', 'cell'), ('cell', 'pw')):
            kernels[row] = dict(type='ADTimeDerivative', variable=row)
            kernels[row+'_cross'] = dict(type='ADCoupledTimeDerivative', variable=row, v=other)
    kernels['gauge'] = dict(type='ScalarLagrangeMultiplier', variable='cell', **{'lambda':'gauge'})
    source = {}
    for row in ('pw', 'cell'):
        source[row] = dict(type='ADReferenceEGPointVolumeInjection', variable=row,
                           reference_mass_source='source', density=density, reference_density=2) if volume else dict(
                               type='ReferenceEGPointMassInjection', variable=row, source='source')
    posts = dict(mass=dict(type='ADElementIntegralMaterialProperty', mat_prop=mass),
                 enrichment=dict(type='ElementIntegralVariablePostprocessor', variable='cell',
                                 execute_on="'INITIAL LINEAR TIMESTEP_END'"))
    if physical:
        posts['density'] = dict(type='ADElementIntegralMaterialProperty', mat_prop=density)
    for params in posts.values():
        params.setdefault('execute_on', "'INITIAL TIMESTEP_END'")
    text = '[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 1\n  ny = 1\n  elem_type = QUAD9\n[]\n'
    for title, entries in (
        ('Variables', variables), ('AuxVariables', aux), ('Materials', materials),
        ('Kernels', kernels), ('UserObjects', {'source':dict(type='ReferenceEGPointMassSource',
            point="'.5 .5 0'", function='.1')}), ('DiracKernels', source),
        ('ScalarKernels', {'gauge':dict(type='AverageValueConstraint', variable='gauge',
                                      pp_name='enrichment', value=0)}), ('Postprocessors', posts)):
        text += section(title, [block(n, p) for n, p in entries.items()])
    text += '''[Executioner]
  type = Transient
  solve_type = NEWTON
  scheme = implicit-euler
  dt = .1
  end_time = .3
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-10
  petsc_options = '-snes_test_jacobian'
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    path.write_text(text)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--evidence-name', default='volume-point-source')
    args = parser.parse_args()
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = hashlib.sha256(library.read_bytes()).hexdigest()
    directory = 'volume-source' if args.evidence_name == 'volume-point-source' else args.evidence_name
    runtime, output = Path('.agent-runtime/reference-model')/directory, Path('build/reference-model')/directory
    runtime.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    records, arrays = [], {}
    for physical in (False, True):
        for volume in (False, True):
            name = ('physical' if physical else 'operator')+('-volume' if volume else '-mass')
            path, base = runtime/(name+'.i'), output/name
            generate(path, physical, volume)
            log = runtime/(name+'.log')
            with log.open('w') as stream:
                result = subprocess.run([str(app), '--n-threads=1', '-i', str(path),
                    'Outputs/file_base='+str(base)], env=dict(os.environ, LD_PRELOAD=str(library)),
                    stdout=stream, stderr=subprocess.STDOUT)
            assert result.returncode == 0, str(log)
            defects = [float(s) for s in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log.read_text())]
            assert defects and max(defects) < 2e-6, defects
            rows = list(csv.DictReader(base.with_suffix('.csv').open()))
            times = np.array([float(r['time']) for r in rows])
            mass = np.array([float(r['mass']) for r in rows])
            dt = np.diff(times)
            if physical:
                density = np.array([float(r['density']) for r in rows])
                expected = np.r_[.5, .5*np.cumprod(1/(1-dt*.05/.25))] if volume else .5+.1*times
                supplied = .05*density[1:] if volume else np.full(len(dt), .1)
            else:
                expected = 1+.1*times
                supplied = np.full(len(dt), .1)
            inventory_defect = float(np.max(abs(mass-mass[0]-np.r_[0, np.cumsum(dt*supplied)])))
            reference_defect = float(np.max(abs(mass-expected)))
            assert inventory_defect < 2e-12 and reference_defect < 3e-11, (name, inventory_defect, reference_defect)
            with Dataset(base.with_suffix('.e')) as mesh:
                nn = list(chartostring(mesh['name_nod_var'][:]))
                pressure = np.asarray(mesh[f'vals_nod_var{nn.index("pw")+1}'][:])
                assert np.max(np.ptp(pressure, axis=1)) < 1e-10
                arrays[name] = pressure
            records.append(dict(case=name, physical_material=physical, prescribed_volume=volume,
                final_inventory=float(mass[-1]), independent_inventory_defect=inventory_defect,
                independent_backward_euler_reference_defect=reference_defect,
                maximum_Jacobian_defect=max(defects), input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                log_sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
            print(records[-1], flush=True)
    equivalence = float(np.max(abs(arrays['operator-volume']-arrays['operator-mass'])))
    assert equivalence < 1e-12
    assert np.max(abs(arrays['physical-volume']-arrays['physical-mass'])) > .01
    receipt = dict(scope='Point-source AD mass conversion, constant-density equivalence and compressible rigid-box inventory; no fracture or multiphase entropy-detector verification',
        cases=records, constant_density_equivalence_defect=equivalence,
        library_sha256=before, library_unchanged=before == hashlib.sha256(library.read_bytes()).hexdigest(),
        app_sha256=hashlib.sha256(app.read_bytes()).hexdigest(),
        driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    assert receipt['library_unchanged']
    Path('validation/evidence/reference-model', args.evidence_name+'.json').write_text(json.dumps(receipt, indent=2)+'\n')


if __name__ == '__main__':
    main()
