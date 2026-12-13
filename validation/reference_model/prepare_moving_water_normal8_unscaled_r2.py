"""Test unscaled residual weighting on the same moving-case fine preparation.

Reuse the qualified traction-free equilibrium as an initial guess, not as the
new mesh's equilibrium. Preserve material, seed, boundary data and tolerances.
This static prerequisite supplies no propagation or opening-resolution result.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import resource
import signal
import time
import subprocess
import sys
import types

import mpi_case_runner as runner
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha
from compare_joint_startup_scales import section


NAME = 'moving-water-normal8-unscaled-preparation-r2'
E = Path('validation/evidence/reference-model')
ROOT = Path('.agent-runtime/reference-model') / NAME
CONFIG = E / (NAME + '-input-r1.json')
APP = Path('.agent-runtime/maintained-pressure-work-source-r1/moose_app/four_phase_fracture-opt').resolve()
LIBRARY = APP.parent / 'lib/libfour_phase_fracture-opt.so.0'


def prepare():
    assert not ROOT.exists() and not CONFIG.exists()
    source_name = 'moving-water-normal106-traction-free-preparation-r1-prepare'
    source_path = E / (source_name + '.json')
    source = checked(source_path)
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    paths = [Path(__file__), source_path]
    for suffix in ['equilibrium-r1', 'domain-r1']:
        path = E / ('moving-water-normal106-traction-free-preparation-r1-' + suffix + '.json')
        assert checked(path)['passed']
        paths.append(path)
    hierarchy_path = E / 'localwell-normal-preparation-hierarchy-r1.json'
    hierarchy = checked(hierarchy_path)
    assert hierarchy['passed'] and hierarchy['all_levels_nested']
    target = next(r for r in hierarchy['records'] if r['level'] == 658)
    mesh = Path(target['mesh']).resolve()
    assert sha(mesh) == target['mesh_sha256'] and target['elements'] == 65376
    assert sha(LIBRARY) == '7b03500cb7c2d47735d00dfd4fcc9cdd071a0df74a9da42f5d70879f56bc67af'
    old_app = Path(source['parameters']['app']).resolve()
    matched = []
    for relative in ['src/materials/ADReferenceDamageEnergy.C',
            'include/materials/ADReferenceDamageEnergy.h',
            'include/utils/ReferenceDamageConstitutive.h',
            'src/kernels/ADFractureMixtureMomentum.C',
            'include/kernels/ADFractureMixtureMomentum.h',
            'src/kernels/ADFractureWeakBalance.C',
            'include/kernels/ADFractureWeakBalance.h',
            'src/problems/FractureProblem.C', 'include/problems/FractureProblem.h']:
        a, b = old_app.parent / relative, APP.parent / relative
        assert a.read_bytes() == b.read_bytes(), relative
        paths.extend([a, b])
        matched.append(relative)
    original = Path(source['command'][source['command'].index('-i') + 1])
    assert sha(original) == source['input_sha256']
    text = before = original.read_text()
    mesh_section = f'''[Mesh]
  [file]
    type = FileMeshGenerator
    file = {mesh}
  []
  [starter]
    type = BoundingBoxNodeSetGenerator
    input = file
    new_boundary = starter
    bottom_left = '2 2.99999999 0'
    top_right = '4 3.00000001 0'
  []
  [pin_origin]
    type = BoundingBoxNodeSetGenerator
    input = starter
    new_boundary = pin_origin
    bottom_left = '-1e-10 -1e-10 -1e-10'
    top_right = '1e-10 1e-10 1e-10'
  []
  [pin_rotation]
    type = BoundingBoxNodeSetGenerator
    input = pin_origin
    new_boundary = pin_rotation
    bottom_left = '5.9999999999 -1e-10 -1e-10'
    top_right = '6.0000000001 1e-10 1e-10'
  []
[]
'''
    text = text.replace(section(before, 'Mesh'), mesh_section)
    old_guess = Path('build/reference-model') / (source['parameters']['preparation_initial_guess'] + '.e')
    guess = Path('build/reference-model') / (source_name + '.e')
    assert text.count(str(old_guess)) == 1
    text = text.replace(str(old_guess), str(guess))
    assert text.count('    from_subdomains = domain') == 3
    assert section(text, 'ICs') == section(before, 'ICs')
    for title in ['Variables', 'AuxVariables', 'Materials', 'Kernels', 'BCs',
                  'Bounds', 'Executioner', 'Outputs', 'Postprocessors']:
        assert section(before, title) == section(text, title), title
    stopped_path = E / 'moving-water-normal8-candidate-traction-free-preparation-r1-prepare.json'
    stopped = checked(stopped_path)
    assert stopped['exit_code'] != 0 and stopped['all_ranks_library_verified']
    stopped_deck = Path(stopped['command'][stopped['command'].index('-i') + 1])
    assert sha(stopped_deck) == stopped['input_sha256']
    assert text == stopped_deck.read_text()
    assessment = E / 'moving-water-normal8-tangent-assessment-r1.json'
    rows = E / 'moving-water-normal8-snapshot-rows-r1.json'
    assert checked(assessment)['diagnostic_completed']
    physical = checked(rows)['independent_state']
    assert not physical['force_gate_passed'] and physical['damage_KKT_gate_passed']
    original_text = text
    assert text.count('  automatic_scaling = true') == 1
    text = text.replace('  automatic_scaling = true', '  automatic_scaling = false')
    old_posts = section(text, 'Postprocessors')
    diagnostics = ''
    for variable in ['ux', 'uy', 'd']:
        diagnostics += f"  [unscaled_residual_{variable}]\n    type = DiscreteVariableResidualNorm\n    variable = {variable}\n    norm_type = l_inf\n    include_scaling_factor = false\n    execute_on = 'NONLINEAR TIMESTEP_END'\n  []\n"
    new_posts = old_posts[:-3] + diagnostics + '[]\n'
    text = text.replace(old_posts, new_posts)
    old_outputs = section(text, 'Outputs')
    new_outputs = "[Outputs]\n  csv = false\n  console = false\n  exodus = true\n  [console]\n    type = Console\n    execute_postprocessors_on = 'INITIAL NONLINEAR TIMESTEP_END'\n  []\n  [csv]\n    type = CSV\n    execute_on = 'INITIAL NONLINEAR TIMESTEP_END'\n  []\n[]\n"
    text = text.replace(old_outputs, new_outputs)
    assert text.replace(new_posts, old_posts).replace(new_outputs, old_outputs).replace('  automatic_scaling = false', '  automatic_scaling = true') == original_text
    paths.extend([stopped_path, stopped_deck, assessment, rows])
    ROOT.mkdir()
    deck = ROOT / 'prepare.i'
    deck.write_text(text)
    params = copy.deepcopy(source['parameters'])
    params.update(name=NAME, app=str(APP), preparation_initial_guess=source_name,
        preparation_initial_guess_receipt_sha256=sha(source_path),
        preparation_initial_guess_exodus_sha256=sha(guess),
        mesh_file=str(mesh), reference_mesh_sha256=sha(mesh),
        normal_preparation_level=658, reference_element_count=65376,
        preparation_automatic_scaling=False, residual_metric_control=True,
        mpi_entrypoint_source=str(Path(__file__).resolve()),
        mpi_entrypoint_sha256=sha(__file__), physical_opening_resolution_verified=False)
    paths.extend([hierarchy_path, mesh, original, guess, deck, APP, LIBRARY])
    CONFIG.write_text(json.dumps(dict(scope=__doc__, input_prepared=True,
        application_executed=False, deck=str(deck), deck_sha256=sha(deck),
        parameters=params, static_consuming_sources_byte_identical=matched,
        only_input_changes=['automatic_scaling: true to false', 'Passive unscaled residual postprocessors and their console/CSV output'],
        decision='Compare original independent physical force, damage, domain and energy gates; raw solver norms across metrics are not compared',
        wall_cap_seconds=1800, address_space_GiB_per_process=8, ranks=4,
        aggregate_RSS_cap_GiB=24, minimum_MemAvailable_GiB=6,
        cpus=[0, 1, 4, 5], independent_equilibrium_and_domain_audits_required=True,
        propagation_or_achieved_opening_resolution_verified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(CONFIG, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    if not args.execute:
        prepare()
        return
    config = checked(CONFIG)
    assert not (E / (NAME + '-prepare.json')).exists()
    assert sha(LIBRARY) == '7b03500cb7c2d47735d00dfd4fcc9cdd071a0df74a9da42f5d70879f56bc67af'
    os.sched_setaffinity(0, {0, 1, 4, 5})
    os.nice(10)
    syntax_log = ROOT / 'syntax.log'
    with syntax_log.open('x') as stream:
        syntax = subprocess.run([str(APP), '--n-threads=1', '-i', config['deck'], '--check-input'],
            stdout=stream, stderr=subprocess.STDOUT, timeout=90,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
    assert syntax.returncode == 0 and 'Syntax OK' in syntax_log.read_text()
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    real_popen = subprocess.Popen

    def limit():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s', '1800',
                      str(launcher), '--bind-to', 'none', *command[1:]]
        kwargs['preexec_fn'] = limit
        kwargs['start_new_session'] = True
        kwargs['env'] = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
        child = real_popen(command, **kwargs)

        class Watched:
            def __init__(self):
                self.last_check = 0.
                self.stopped_at = None

            def __getattr__(self, key):
                return getattr(child, key)

            def poll(self):
                code = child.poll()
                if code is not None:
                    return code
                now = time.monotonic()
                if now - self.last_check < 1:
                    return None
                self.last_check = now
                rss = 0
                for pid in runner.descendants(child.pid):
                    try:
                        values = Path('/proc', str(pid), 'status').read_text().splitlines()
                        rss += next(int(line.split()[1]) * 1024 for line in values if line.startswith('VmRSS:'))
                    except (FileNotFoundError, ProcessLookupError, StopIteration):
                        pass
                mem = Path('/proc/meminfo').read_text().splitlines()
                available = next(int(line.split()[1]) * 1024 for line in mem if line.startswith('MemAvailable:'))
                if self.stopped_at is None and (rss > 24 * 1024**3 or available < 6 * 1024**3):
                    self.stopped_at = now
                    (ROOT / 'resource-guard-stop.json').write_text(json.dumps(dict(
                        reason='declared aggregate RSS or free-memory budget', aggregate_RSS_bytes=rss,
                        MemAvailable_bytes=available, stopped_unix=time.time()), indent=2) + '\n')
                    try:
                        os.killpg(child.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                if self.stopped_at is not None and now - self.stopped_at > 10:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                return child.poll()

        return Watched()

    runner.RANKS = 4
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    runner.run(APP, Path(config['deck']), Path('build/reference-model') / (NAME + '-prepare'),
               ROOT, NAME + '-prepare', config['parameters'])


if __name__ == '__main__':
    main()
