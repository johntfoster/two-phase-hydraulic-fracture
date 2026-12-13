"""Prepare the isolated energy-globalized numerical initializer or original polish.

The numerical mode uses one uniform energy/gradient scale and the compiled
merit adapter. Polish restores the original physical app, static equations,
row scaling and solver settings. The fine control permits a declared longer
resource budget. Neither mode advances physical flow time.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import re
import resource
import subprocess
import sys
import types

import mpi_case_runner as runner
from static_block_initializer_r3 import children, grouped
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True)
    parser.add_argument('--guess', required=True)
    parser.add_argument('--build-receipt', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--mode', choices=['proximal', 'polish'], required=True)
    parser.add_argument('--cpus', type=int, nargs='+', required=True)
    parser.add_argument('--steps', type=int, default=1)
    parser.add_argument('--pseudo-dt', type=float, default=1.)
    parser.add_argument('--wall', type=int, required=True)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--reverse-input-for-control', action='store_true')
    parser.add_argument('--displacement-metric',type=float,default=0.)
    args = parser.parse_args()
    assert not args.reverse_input_for_control or args.mode == 'proximal'
    assert args.displacement_metric>=0 and (args.mode=='proximal' or args.displacement_metric==0)
    assert len(args.cpus) == len(set(args.cpus))
    assert 0 < args.steps <= 10 and 0 < args.pseudo_dt <= 10 and 0 < args.wall <= 14400
    E = Path('validation/evidence/reference-model')
    root = Path('.agent-runtime/reference-model') / args.name
    preflight = E / (args.name + '-input-r1.json')
    spec = dict(config=args.config, guess=args.guess, build_receipt=args.build_receipt, mode=args.mode,
                cpus=args.cpus, steps=args.steps, pseudo_dt=args.pseudo_dt, wall=args.wall,
                reverse_input_for_control=args.reverse_input_for_control,displacement_metric=args.displacement_metric)
    if not args.execute:
        assert not root.exists() and not preflight.exists()
        template_path = E / (args.config + '.json')
        template = checked(template_path)
        assert template['input_prepared'] and not template['application_executed']
        build_path=Path(args.build_receipt);build=checked(build_path)
        assert build['passed'] and build['protected_libraries_and_executable_unchanged']
        assert not build['static_initialization_qualified']
        original = Path(template['deck'])
        assert sha(original) == template['deck_sha256']
        before = original.read_text()
        assert set(children(before, 'Variables')) == {'ux', 'uy', 'd'}
        assert 'type = Steady' in section(before, 'Executioner')
        assert 'rate_coefficient' not in section(before, 'Kernels')
        guess_path = E / (args.guess + '.json')
        guess = checked(guess_path)
        assert guess['exit_code'] == 0 and guess['all_ranks_library_verified']
        assert guess['parameters']['material'] == template['parameters']['material']
        field = Path('build/reference-model') / (args.guess + '.e')
        assert sha(field) == guess['bindings'][str(field)]
        from netCDF4 import Dataset, chartostring
        with Dataset(field) as f:
            assert list(chartostring(f['eb_names'][:])) == ['domain']
        objects = children(before, 'UserObjects')
        assert set(objects) == {'initial_guess'}
        old = objects['initial_guess']
        new = re.sub(r'^    mesh = .+$', '    mesh = ' + str(field.resolve()), old, flags=re.M)
        text = before.replace(old, new)
        # The older import used a source block named 0; these saved fields
        # explicitly export the block as domain. The target block is unchanged.
        ic = section(text, 'ICs')
        imported = re.sub(r"^    from_subdomains = .*?$", '    from_subdomains = domain', ic, flags=re.M)
        text = text.replace(ic, imported)
        if args.mode == 'proximal':
            kernels = children(text, 'Kernels')
            damage = kernels['damage']
            changed = damage.replace('    variable = d\n', '    variable = d\n    rate_coefficient = 1\n')
            assert changed != damage
            text = text.replace(damage, changed)
            executioner = section(text, 'Executioner')
            transient = executioner.replace('  type = Steady\n',
                '  type = Transient\n  scheme = implicit-euler\n'
                '  start_time = 0\n  dt = ' + repr(args.pseudo_dt) + '\n'
                '  end_time = ' + repr(args.steps * args.pseudo_dt) + '\n'
                '  num_steps = ' + str(args.steps) + '\n  abort_on_solve_fail = true\n')
            assert transient != executioner
            text = text.replace(executioner, transient)
            assert text.replace(changed, damage).replace(transient, executioner) == before.replace(old, new).replace(ic, imported)
        for title in ['Problem', 'Mesh', 'Variables', 'AuxVariables', 'Functions',
                      'Materials', 'BCs', 'Bounds', 'Postprocessors', 'Outputs']:
            assert section(text, title) == section(before, title), title
        if args.mode == 'polish':
            for title in ['Kernels', 'Executioner']:
                assert section(text, title) == section(before, title)
        m=template['parameters']['material']
        nonlinear_absolute=float(re.search(r'^  nl_abs_tol = (.+)$',section(before,'Executioner'),re.M)[1])
        raw_l2_goal=.1*min(m['G']*1e-10,m['reference_solid_fraction']*m['toughness']*1e-4)
        common_scale=nonlinear_absolute/raw_l2_goal
        assert template['parameters']['material']['capillary_offset']==0
        assert template['parameters']['material']['capillary_curvature']==0
        if args.mode=='proximal':
            blocks=children(text,'Variables')
            scaled=[block.replace('  ['+name+']\n','  ['+name+']\n    scaling = '+repr(common_scale)+'\n',1) for name,block in blocks.items()]
            assert all('scaling =' not in block for block in blocks.values())
            text=text.replace(section(text,'Variables'),grouped('Variables',scaled))
            blocks=children(text,'Materials')
            extra='  [initialization_merit]\n    type = ADStaticInitializationMerit\n    damage = d\n    rate_coefficient = 1\n  []\n'
            if args.displacement_metric:
                extra=extra.replace('    rate_coefficient = 1\n',"    rate_coefficient = 1\n    displacements = 'ux uy'\n    displacement_rate_coefficient = "+repr(args.displacement_metric)+'\n')
                kernels=children(text,'Kernels')
                metrics=['  [displacement_metric_'+name+']\n    type = CoefTimeDerivative\n    variable = '+name+'\n    Coefficient = '+repr(args.displacement_metric)+'\n  []\n' for name in ['ux','uy']]
                text=text.replace(section(text,'Kernels'),grouped('Kernels',[*kernels.values(),*metrics]))
            text=text.replace(section(text,'Materials'),grouped('Materials',[*blocks.values(),extra]))
            blocks=children(text,'UserObjects')
            extra='  [energy_search]\n    type = StaticEnergyLineSearch\n    merit = initialization_merit\n    energy_scale = '+repr(common_scale)+'\n    reverse_input_for_control = '+str(args.reverse_input_for_control).lower()+'\n  []\n'
            text=text.replace(section(text,'UserObjects'),grouped('UserObjects',[*blocks.values(),extra]))
            blocks=children(text,'Postprocessors')
            extra="  [initialization_merit]\n    type = ADElementIntegralMaterialProperty\n    mat_prop = static_initialization_merit\n    execute_on = 'INITIAL TIMESTEP_END CUSTOM'\n  []\n"
            text=text.replace(section(text,'Postprocessors'),grouped('Postprocessors',[*blocks.values(),extra]))
            assert text.count('  automatic_scaling = true\n')==1
            text=text.replace('  automatic_scaling = true\n','  automatic_scaling = false\n')
        app = Path(build['app'] if args.mode=='proximal' else template['parameters']['app']).resolve()
        library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
        original_library='7b03500cb7c2d47735d00dfd4fcc9cdd071a0df74a9da42f5d70879f56bc67af'
        assert guess['library_sha256'] in [original_library,build['library_sha256']]
        assert sha(library)==(build['library_sha256'] if args.mode=='proximal' else original_library)
        root.mkdir()
        deck = root / 'prepare.i'
        deck.write_text(text)
        p = copy.deepcopy(template['parameters'])
        p.update(name=args.name,app=str(app),
            numerical_energy_globalization=args.mode=='proximal',
            reverse_input_for_control=args.reverse_input_for_control,
            numerical_reverse_Newton_trial=args.mode=='proximal',
            uniform_energy_gradient_scale=common_scale if args.mode=='proximal' else None,
            uniform_raw_residual_L2_goal=raw_l2_goal if args.mode=='proximal' else None,
            scale_derived_from_unchanged_physical_component_gates=True,
            stage='static_proximal_initializer' if args.mode == 'proximal' else 'mechanical_preparation',
            preparation_initial_guess=args.guess, numerical_proximal_initializer=True,
            numerical_proximal_term_removed=args.mode == 'polish',
            numerical_proximal_coefficient=1. if args.mode == 'proximal' else 0.,
            numerical_displacement_proximal_coefficient=args.displacement_metric,
            all_numerical_metrics_removed=args.mode=='polish',
            numerical_pseudo_dt=args.pseudo_dt, numerical_pseudo_steps=args.steps,
            physical_time_advanced=False, physical_damage_viscosity_changed=False,
            original_static_tolerances_unchanged=True,
            physical_opening_resolution_verified=False,
            mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
        paths = [Path(__file__), build_path, Path('validation/prototypes/static_energy_merit_r5/TRACEABILITY.md'), template_path, original, guess_path, field, deck,
                 app, library, Path('validation/reference_model/static_block_initializer_r3.py')]
        preflight.write_text(json.dumps(dict(scope=__doc__, input_prepared=True,
            application_executed=False, deck=str(deck), deck_sha256=sha(deck),
            spec=spec, parameters=p, original_static_polish_required=True,
            bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
        print(preflight, flush=True)
        return
    config = checked(preflight)
    assert config['spec'] == spec
    assert not (E / (args.name + '.json')).exists()
    os.sched_setaffinity(0, set(args.cpus))
    app = Path(config['parameters']['app'])
    with (root / 'syntax.log').open('x') as stream:
        result = subprocess.run([str(app), '--n-threads=1', '-i', config['deck'], '--check-input'],
            stdout=stream, stderr=subprocess.STDOUT, timeout=90,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
    assert result.returncode == 0 and 'Syntax OK' in (root / 'syntax.log').read_text()
    real_popen = subprocess.Popen
    launcher = Path(sys.prefix) / 'bin/mpiexec'

    def limit():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s', str(args.wall),
                      str(launcher), '--bind-to', 'none', *command[1:]]
        kwargs.update(preexec_fn=limit, start_new_session=True,
                      env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        return real_popen(command, **kwargs)

    runner.RANKS = len(args.cpus)
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    runner.run(app, Path(config['deck']), Path('build/reference-model') / args.name,
               root, args.name, config['parameters'])


if __name__ == '__main__':
    main()
