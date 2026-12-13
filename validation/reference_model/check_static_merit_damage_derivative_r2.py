"""Check the compiled zero-rate merit derivative against an assembled damage row.

This diagnostic holds displacement and pressure fixed, varies the sole interior
Q1 damage node of a two-by-two Q2 mesh, and performs no equilibrium solve.
It does not qualify a positive-rate initializer or physical crack opening.
"""
from pathlib import Path
import csv
import json
import os
import subprocess
import time
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {12})
    name = 'static-merit-zero-rate-damage-derivative-r2'
    E = Path('validation/evidence/reference-model')
    root = Path('.agent-runtime/reference-model') / name
    output = E / (name + '.json')
    assert not root.exists() and not output.exists()
    root.mkdir()
    source = Path('.agent-runtime/reference-model/static-energy-merit-scaled-invariant-r1/prepare.i')
    receipt_path = E / 'static-energy-merit-scaled-invariant-r1.json'
    receipt = checked(receipt_path)
    assert receipt['exit_code'] == 0 and receipt['all_ranks_library_verified']
    app = Path(receipt['parameters']['app'])
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    expected = receipt['library_sha256']
    assert sha(library) == expected
    scale = receipt['parameters']['uniform_energy_gradient_scale']
    original = source.read_text()
    text = original
    text = text.replace(section(text, 'Mesh'), '''[Mesh]
  type = GeneratedMesh
  dim = 2
  nx = 2
  ny = 2
  elem_type = QUAD9
[]
''')
    for title in ['ICs', 'Functions', 'BCs', 'Bounds', 'UserObjects']:
        text = text.replace(section(text, title), '[' + title + ']\n[]\n')
    text = text.replace('rate_coefficient = 1', 'rate_coefficient = 0')
    text = text.replace(section(text, 'Executioner'), '''[Executioner]
  type = Transient
  dt = 0.001
  end_time = 0.001
  num_steps = 1
  automatic_scaling = false
  solve_type = NEWTON
  nl_abs_tol = 1e-14
  [Quadrature]
    order = SEVENTH
  []
[]
''')
    text = text.replace(section(text, 'Outputs'), '[Outputs]\n  csv = true\n[]\n')
    cases = []
    bindings = {str(p): sha(p) for p in [Path(__file__), source, receipt_path, library]}
    plan = E / (name + '-plan.json')
    assert not plan.exists()
    plan.write_text(json.dumps(dict(scope=__doc__, perturbations=[0, .01, -.01, .001, -.001, .0001, -.0001, .00001, -.00001],
        common_scale=scale, relative_derivative_gate=2e-6, minimum_signal=1e-6,
        positive_rate_control_still_required=True, physical_gates_unchanged=True,
        bindings=bindings), indent=2) + '\n')
    bindings[str(plan)] = sha(plan)
    for index, increment in enumerate([0, .01, -.01, .001, -.001, .0001, -.0001, .00001, -.00001]):
        folder = root / str(index)
        folder.mkdir()
        deck = folder / 'probe.i'
        prefix = folder / 'row'
        functions = '[Functions]\n'
        for variable, expression in [('ux', '.002*x+.0003*y'), ('uy', '-.0002*x-.001*y'),
            ('d', '.3+.04*x+.03*y+' + repr(increment) + '*(1-abs(2*x-1))*(1-abs(2*y-1))')]:
            functions += '  [' + variable + ']\n    type = ParsedFunction\n    expression = \'' + expression + '\'\n  []\n'
        functions += '[]\n'
        ic = '[ICs]\n' + ''.join('  [' + v + ']\n    type = FunctionIC\n    variable = ' + v + '\n    function = ' + v + '\n  []\n' for v in ['ux', 'uy', 'd']) + '[]\n'
        current = text.replace(section(text, 'Functions'), functions).replace(section(text, 'ICs'), ic)
        problem = '[Problem]\n  type = FractureResidualExportProblem\n  export_variables = d\n  export_prefix = ' + str(prefix.resolve()) + '\n[]\n' if index == 0 else '[Problem]\n  type = FractureProblem\n  solve = false\n[]\n'
        current = current.replace(section(current, 'Problem'), problem)
        deck.write_text(current + '\n')
        log = folder / 'probe.log'
        mappings = {}
        with log.open('x') as stream:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck),
                'Outputs/file_base=' + str(folder / 'probe')], stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
            started = time.monotonic()
            while child.poll() is None:
                assert time.monotonic() - started < 120
                try:
                    paths = {line.split()[-1] for line in Path('/proc', str(child.pid), 'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
                    if paths:
                        mappings = {p: sha(p) for p in paths}
                        assert all(value == expected for value in mappings.values())
                except FileNotFoundError:
                    pass
                time.sleep(.05)
        assert mappings
        if index == 0:
            assert child.returncode != 0 and 'SAVED_STATE_RESIDUAL_EXPORT_COMPLETE' in log.read_text()
            rows = list(csv.DictReader(Path(str(prefix) + '.d.0.csv').open()))
            center = [r for r in rows if float(r['x']) == .5 and float(r['y']) == .5]
            assert len(center) == 1 and abs(float(center[0]['solution']) - .335) < 1e-15
            row = float(center[0]['residual'])
            bindings[str(Path(str(prefix) + '.d.0.csv'))] = sha(Path(str(prefix) + '.d.0.csv'))
        else:
            assert child.returncode == 0, log.read_text()[-2000:]
        table = list(csv.DictReader((folder / 'probe.csv').open()))
        assert table
        energy = float(table[0]['initialization_merit'])
        assert abs(energy / float(table[0]['energy']) - 1) < 1e-12
        cases.append(dict(increment=increment, energy=energy, exit_code=child.returncode, mapped_libraries=mappings))
        for path in [deck, log, folder / 'probe.csv']:
            bindings[str(path)] = sha(path)
    derivatives = []
    assert abs(row / scale) > 1e-6
    for i in range(1, len(cases), 2):
        h = cases[i]['increment']
        numerical = scale * (cases[i]['energy'] - cases[i + 1]['energy']) / (2*h)
        derivatives.append(dict(step=h, scaled_energy_derivative=numerical,
            scaled_damage_row=row, relative_error=abs(numerical / row - 1)))
    passed = min(r['relative_error'] for r in derivatives) < 2e-6 and derivatives[-1]['relative_error'] < 2e-6
    assert sha(library) == expected
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed,
        zero_rate_endpoint_only=True, common_scale=scale, assembled_damage_row=row,
        cases=cases, derivatives=derivatives, positive_rate_control_still_required=True,
        fine_initializer_qualified=False, physical_opening_qualified=False,
        bindings=bindings), indent=2) + '\n')
    print(output, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
