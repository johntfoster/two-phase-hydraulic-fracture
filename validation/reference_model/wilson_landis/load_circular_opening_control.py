"""Native opening continuation with a solved pressure and its exterior column.

Replay an audited pressure path's measured opening first, or prescribe an
opening rate after that qualification. Preserve the prepared native variables.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import numpy as np
from netCDF4 import Dataset, chartostring
import pressurized_explicit_grain
from input_file import block
from verify_circular_scalar_pressure_control import replace_section
import mpi_case_runner


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def openings(path):
    with Dataset(path) as f:
        names = list(chartostring(f['name_glo_var'][:]))
        return np.asarray(f['time_whole'][:]), np.asarray(f['vals_glo_var'][:, names.index('opening_probe')])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prepared_case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--equilibrium-gate', required=True)
    parser.add_argument('--domain-gate', required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--reference-case')
    group.add_argument('--opening-rate', type=float)
    parser.add_argument('--reference-work-gate')
    parser.add_argument('--duration', type=float, default=1.)
    parser.add_argument('--dt', type=float, default=.01)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    parent_path = E/(args.prepared_case+'.json')
    parent = json.loads(parent_path.read_text())
    assert parent['exit_code'] == 0 and parent['all_ranks_library_verified']
    p = copy.deepcopy(parent['parameters'])
    assert p['opening_control_variables_declared'] and p['beta_s'] == 0
    assert p['native_variable_order'] == ['d', 'ux', 'uy', 'pw', 'amplitudes', 'pressure_load']
    checkpoint = Path(p['checkpoint_manifest'])
    gates = [E/(n+'.json') for n in [args.equilibrium_gate, args.domain_gate]]
    paths = [Path(__file__), parent_path, checkpoint, *gates]
    for path in [parent_path, checkpoint, *gates]:
        record = json.loads(path.read_text())
        if path in gates:
            assert record['passed'] and record['case'] == args.prepared_case
        for source, digest in record['bindings'].items():
            assert sha(source) == digest, source
    base = Path('build/reference-model/wilson-landis')/args.prepared_case
    start_times, start_values = openings(base.with_suffix('.e'))
    start, initial_opening = float(start_times[-1]), float(start_values[-1])
    paths.append(base.with_suffix('.e'))
    if args.reference_case:
        assert args.reference_work_gate
        reference = E/(args.reference_case+'.json')
        work_gate = E/(args.reference_work_gate+'.json')
        old = json.loads(reference.read_text())
        work = json.loads(work_gate.read_text())
        assert old['exit_code'] == 0 and work['passed'] and work['case'] == args.reference_case
        for record in [old, work]:
            for source, digest in record['bindings'].items():
                assert sha(source) == digest, source
        for key in ['G', 'K', 'K_s', 'reference_solid_fraction', 'Gc', 'ell_s', 'radius', 'modes', 'opening_scale']:
            assert old['parameters'][key] == p[key], key
        field = base.parent/(args.reference_case+'.e')
        times, values = openings(field)
        assert times[0] == start and len(times) > 1
        values = values+(initial_opening-values[0])
        values[0] = initial_opening
        end, dt = float(times[-1]), float(old['parameters']['dt'])
        target = dict(type='PiecewiseLinear', x="'"+' '.join(f'{v:.17g}' for v in times)+"'",
                      y="'"+' '.join(f'{v:.17g}' for v in values)+"'")
        p.update(reference_pressure_case=args.reference_case,
                 opening_target_times=times.tolist(), opening_target_values=values.tolist())
        paths += [reference, work_gate, field]
    else:
        assert args.opening_rate > 0 and args.dt > 0 and args.duration >= args.dt
        end, dt = start+args.duration, args.dt
        target = dict(type='ParsedFunction', expression=f"'{initial_opening:.17g}+{args.opening_rate:.17g}*(t-{start:.17g})'")
        p.update(opening_rate=args.opening_rate)
    native = base.parent/(base.name+'_cp')/'0001'
    assert Path(str(native)+'-mesh.cpa.gz').is_dir()
    original = Path(parent['command'][parent['command'].index('-i')+1])
    original_text = original.read_text()
    assert '[Problem]' not in original_text
    text, count = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
             f'[Mesh]\n  file = {native.resolve()}-mesh.cpa.gz\n[]\n', original_text, flags=re.M | re.S)
    assert count == 1
    text, count = re.subn(r'^\[ICs\]\n.*?^\[\]\n', '', text, flags=re.M | re.S)
    assert count == 1
    text = re.sub(r'^    initial_condition = .*\n', '', text, flags=re.M)
    text = f'[Problem]\n  restart_file_base = {native.resolve()}\n[]\n'+text
    text = replace_section(text, 'Functions', lambda s: s+block('opening_target', target)+'\n')
    def controls(s):
        control = re.search(r'^  \[load_control\]\n.*?^  \[\]', s, re.M | re.S)
        assert control and '    field = pw\n' in control[0]
        value = control[0].replace('    field = pw\n', '    field = uy\n').replace('    target = remote_p\n', '    target = opening_target\n')
        return s[:control.start()]+value+s[control.end():]
    text = replace_section(text, 'ScalarKernels', controls)
    lower = re.search(r'^  \[lower\]\n.*?^  \[\]', text, re.M | re.S)
    assert lower and 'type = ConstantBounds' in lower[0]
    value = re.sub(r'^    bound_value = .*\n', '', lower[0].replace('type = ConstantBounds', 'type = VariableOldValueBounds'), flags=re.M)
    text = text[:lower.start()]+value+text[lower.end():]
    assert text.count('  type = Steady\n') == 1
    text = text.replace('  type = Steady\n', f'  type = Transient\n  scheme = implicit-euler\n  start_time = {start:.17g}\n  dt = {dt:.17g}\n  dtmin = {dt/128:.17g}\n  end_time = {end:.17g}\n')
    for title in ['Variables', 'Materials', 'Kernels', 'UserObjects', 'BCs']:
        pattern = r'^\['+title+r'\]\n.*?^\[\]\n'
        assert re.search(pattern, text, re.M | re.S)[0] == re.search(pattern, original_text, re.M | re.S)[0], title
    runtime = Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    output_base = base.with_name(args.name)
    assert not output_base.with_suffix('.e').exists()
    deck = runtime/'solid.i'
    deck.write_text(text)
    manifest = runtime/'opening-loading-manifest.json'
    paths += [original, deck, Path(__file__).with_name('verify_circular_scalar_pressure_control.py')]
    p.pop('fresh_preparation_no_native_state_reused', None)
    p.update(name=args.name, stage='opening_control_loading', native_preparation_case=args.prepared_case,
             start=start, end=end, dt=dt, prepared_control_opening=initial_opening,
             native_variable_order_unchanged=True, physical_case_manifest=str(manifest),
             mpi_entrypoint_source=str(Path(__file__).resolve()), source_figure_recovery=False)
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    app = Path(p['app'])
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == parent['library_sha256']
    mpi_case_runner.RANKS = parent['parameters']['mpi_ranks']
    mpi_case_runner.run(app, deck, output_base, runtime, args.name, p)
    for source, digest in json.loads(checkpoint.read_text())['bindings'].items():
        assert sha(source) == digest, source


if __name__ == '__main__':
    main()
