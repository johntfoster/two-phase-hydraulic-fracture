"""Native irreversible pressure loading of an audited current circular crack.

Preserve the prepared variable order, material, mesh and modal exterior.
Uniform pressure is a mechanical load; no fluid transport is solved here.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import pressurized_explicit_grain
from input_file import block
import mpi_case_runner


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prepared_case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--equilibrium-gate', required=True)
    parser.add_argument('--domain-gate', required=True)
    parser.add_argument('--dt', type=float, default=.01)
    parser.add_argument('--duration', type=float, default=.02)
    parser.add_argument('--pressure-rate', type=float)
    args = parser.parse_args()
    assert args.dt > 0 and args.duration >= args.dt
    E = Path('validation/evidence/reference-model')
    parent_path = E/(args.prepared_case+'.json')
    parent = json.loads(parent_path.read_text())
    assert parent['exit_code'] == 0 and parent['all_ranks_library_verified']
    p = copy.deepcopy(parent['parameters'])
    assert p['stage'] == 'mechanical_preparation'
    assert p['material_interface'] == 'one_solid_s_g_w' and p['beta_s'] == 0
    checkpoints = Path(p['checkpoint_manifest'])
    gates = [E/(n+'.json') for n in [args.equilibrium_gate, args.domain_gate]]
    for path in [parent_path, checkpoints, *gates]:
        record = json.loads(path.read_text())
        if path in gates:
            assert record['passed'] and record['case'] == args.prepared_case
        for source, digest in record['bindings'].items():
            assert sha(source) == digest, source
    original = Path(parent['command'][parent['command'].index('-i')+1])
    original_text = original.read_text()
    assert '[Problem]' not in original_text and '[AuxKernels]' not in original_text
    source_base = Path('build/reference-model/wilson-landis')/args.prepared_case
    native = source_base.parent/(source_base.name+'_cp')/'0001'
    assert Path(str(native)+'-mesh.cpa.gz').is_dir()
    start = float(parent['history'][-1]['time'])
    assert start == 1.
    end = start+args.duration
    rate = args.pressure_rate if args.pressure_rate is not None else .0004*p['opening_scale']
    assert rate > 0
    text, count = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
                         f'[Mesh]\n  file = {native.resolve()}-mesh.cpa.gz\n[]\n',
                         original_text, flags=re.M | re.S)
    assert count == 1
    text, count = re.subn(r'^\[ICs\]\n.*?^\[\]\n', '', text, flags=re.M | re.S)
    assert count == 1
    text = re.sub(r'^    initial_condition = .*\n', '', text, flags=re.M)
    text = f'[Problem]\n  restart_file_base = {native.resolve()}\n[]\n'+text
    function = re.search(r'^  \[remote_p\]\n.*?^  \[\]', text, re.M | re.S)
    assert function
    load = block('remote_p', dict(type='ParsedFunction',
                 expression=f"'{rate:.17g}*max(t-{start:.17g},0)'"))
    text = text[:function.start()]+load+text[function.end():]
    lower = re.search(r'^  \[lower\]\n.*?^  \[\]', text, re.M | re.S)
    assert lower and 'type = ConstantBounds' in lower[0]
    bound = lower[0].replace('type = ConstantBounds', 'type = VariableOldValueBounds')
    bound = re.sub(r'^    bound_value = .*\n', '', bound, flags=re.M)
    text = text[:lower.start()]+bound+text[lower.end():]
    text += '[AuxKernels]\n'+block('uniform_pressure', dict(type='FunctionAux',
                  variable='pw', function='remote_p', execute_on="'INITIAL TIMESTEP_BEGIN'"))+'\n[]\n'
    assert text.count('  type = Steady\n') == 1
    text = text.replace('  type = Steady\n',
            f'  type = Transient\n  scheme = implicit-euler\n  start_time = {start:.17g}\n'
            f'  dt = {args.dt:.17g}\n  dtmin = {args.dt/128:.17g}\n  end_time = {end:.17g}\n')
    for title in ['Variables', 'Materials', 'UserObjects', 'ScalarKernels', 'BCs']:
        pattern = r'^\['+title+r'\]\n.*?^\[\]\n'
        assert re.search(pattern, text, re.M | re.S)[0] == re.search(pattern, original_text, re.M | re.S)[0], title
    runtime = Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'solid.i'
    deck.write_text(text)
    app = Path(p['app'])
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == parent['library_sha256']
    manifest = runtime/'native-loading-manifest.json'
    paths = [Path(__file__), parent_path, checkpoints, original, deck, *gates]
    p.update(name=args.name, stage='prescribed_pressure_loading',
             native_preparation_case=args.prepared_case, start=start, end=end,
             dt=args.dt, pressure_rate=rate, pressure=rate*args.duration,
             physical_case_manifest=str(manifest), mpi_entrypoint_source=str(Path(__file__).resolve()),
             native_variable_order_unchanged=True,
             loading_authority='eq:active-exterior-loaded-functional; eq:active-constituent-piola; eq:active-constituent-damage-force',
             source_figure_recovery=False)
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    mpi_case_runner.RANKS = parent['parameters']['mpi_ranks']
    mpi_case_runner.run(app, deck, source_base.with_name(args.name), runtime, args.name, p)
    for source, digest in json.loads(checkpoints.read_text())['bindings'].items():
        assert sha(source) == digest, source


if __name__ == '__main__':
    main()
