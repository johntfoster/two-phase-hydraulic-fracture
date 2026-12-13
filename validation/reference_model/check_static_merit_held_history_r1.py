"""Qualify a diagnostic merit derivative with previous damage held fixed.

Compare zero rate and a nonzero numerical penalty at the same perturbed fields.
The compiled diagnostic accepts no Newton update or physical flow step.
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
    E = Path('validation/evidence/reference-model')
    name = 'static-merit-held-history-r1'
    root = Path('.agent-runtime/reference-model') / name
    out = E / (name + '.json')
    assert not root.exists() and not out.exists()
    build_path = E / 'static-energy-merit-directional-source-r1-build-r1.json'
    build = checked(build_path)
    assert build['passed'] and build['protected_libraries_and_executable_unchanged']
    app = Path(build['app'])
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    expected = build['library_sha256']
    template = Path('.agent-runtime/reference-model/static-merit-zero-rate-damage-derivative-r2/0/probe.i')
    zero_check = E / 'static-merit-zero-rate-damage-derivative-r2.json'
    assert checked(zero_check)['passed']
    root.mkdir()
    scale = .0009999999999999998
    offset, dt = .02, .001
    rows = []
    paths = [Path(__file__), build_path, template, zero_check]
    for rate in [0, 1]:
        folder = root / ('rate' + str(rate))
        folder.mkdir()
        deck = folder / 'probe.i'
        data = folder / 'samples.csv'
        text = template.read_text()
        problem = '[Problem]\n  type = FractureMeritDirectionalProbeProblem\n  probe_output = ' + str(data.resolve()) + '\n  probe_merit = initialization_merit\n  probe_scale = ' + repr(scale) + '\n  probe_offset = ' + repr(offset) + '\n[]\n'
        text = text.replace(section(text, 'Problem'), problem)
        assert text.count('rate_coefficient = 0') == 2
        text = text.replace('rate_coefficient = 0', 'rate_coefficient = ' + str(rate))
        deck.write_text(text)
        log = folder / 'probe.log'
        mappings = {}
        with log.open('x') as stream:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck),
                'Outputs/file_base=' + str(folder / 'probe')], stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
            started = time.monotonic()
            while child.poll() is None:
                assert time.monotonic() - started < 180
                try:
                    libraries = {line.split()[-1] for line in Path('/proc', str(child.pid), 'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
                    if libraries:
                        mappings = {p: sha(p) for p in libraries}
                        assert all(h == expected for h in mappings.values())
                except FileNotFoundError:
                    pass
                time.sleep(.05)
        assert mappings and child.returncode != 0 and 'STATIC_MERIT_DIRECTIONAL_PROBE_COMPLETE' in log.read_text()
        samples = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(data.open())]
        assert len(samples) == 7 and samples[0]['perturbation'] == 0
        assert abs(samples[0]['current_damage'] - .355) < 1e-14
        derivatives = []
        for i in [1, 3, 5]:
            plus, minus = samples[i:i + 2]
            h = plus['perturbation']
            assert minus['perturbation'] == -h
            value = (plus['scaled_merit'] - minus['scaled_merit']) / (2 * h)
            derivatives.append(dict(step=h, energy_derivative=value,
                damage_row=samples[0]['scaled_damage_row'],
                relative_error=abs(value / samples[0]['scaled_damage_row'] - 1)))
        rows.append(dict(rate=rate, samples=samples, derivatives=derivatives,
            mapped_libraries=mappings, actual_exit_code=child.returncode,
            diagnostic_termination=True,
            passed=all(r['relative_error'] < 2e-6 for r in derivatives)))
        paths.extend([deck, log, data, folder / 'probe.csv'])
    zero, positive = (r['samples'][0] for r in rows)
    energy_increment = positive['scaled_merit'] - zero['scaled_merit']
    row_increment = positive['scaled_damage_row'] - zero['scaled_damage_row']
    expected_energy = scale * offset**2 / (2 * dt * 9)
    expected_row = scale * offset / (dt * 9)
    mass_check = dict(reference_Q1_mass_integral=1/9, fixed_old_field=True,
        scaled_penalty_energy=energy_increment, independent_energy=expected_energy,
        scaled_penalty_row=row_increment, independent_row=expected_row,
        energy_relative_error=abs(energy_increment / expected_energy - 1),
        residual_relative_error=abs(row_increment / expected_row - 1))
    mass_check['passed'] = max(mass_check['energy_relative_error'], mass_check['residual_relative_error']) < 1e-10
    passed = all(r['passed'] for r in rows) and mass_check['passed']
    assert sha(library) == expected
    out.write_text(json.dumps(dict(scope=__doc__, passed=passed, cohorts=rows,
        independent_penalty_mass_check=mass_check,
        fine_initializer_qualified=False, physical_opening_qualified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(out, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
