"""Test the split stopping norm at exact upper and lower contact roots.

The bounded equation is d-2=0 or d+1=0 on 0<=d<=1; its VI root has a
nonzero raw force. The independent flow equation is p-0.3=0. A correct
constrained stopping check must accept both roots with zero VI defect.
"""
from pathlib import Path
import json
import os
import subprocess
import sys
import types

from verify_kgd_bracket_prefix import sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    E = Path('validation/evidence/reference-model')
    name = 'LW-active-bound-convergence-control-r1'
    output = E / (name + '.json')
    assert not output.exists()
    app = Path('.agent-runtime/lee-wheeler-extrapolated-momentum-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(library)
    os.sched_setaffinity(0, {14})
    os.nice(10)
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    def launch(command, **kwargs):
        command[:] = ['/usr/bin/timeout', '60', str(launcher), '--bind-to', 'none', *command[1:]]
        return subprocess.Popen(command, **kwargs)
    runner.RANKS = 1
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    records, paths = [], [Path(__file__), app, library]
    for label, force, expected in [('upper', 'd-2', 1.), ('lower', 'd+1', 0.)]:
        case = name + '-' + label
        root = Path('.agent-runtime/reference-model/wilson-landis') / case
        root.mkdir(exist_ok=False)
        deck = root / 'control.i'
        deck.write_text('''[Problem]
  type = LeeWheelerProblem
  nl_sys_names = 'mechanics flow'
  extra_tag_solutions = split_previous
[]
[Mesh]
  type = GeneratedMesh
  dim = 2
  nx = 1
  ny = 1
  elem_type = QUAD9
[]
[Variables]
  [d]
    solver_sys = mechanics
    initial_condition = 0.4
  []
  [p]
    solver_sys = flow
  []
[]
[AuxVariables]
  [bounds_dummy]
  []
[]
[UserObjects]
  [lag]
    type = FlowMechanicsSplitLag
    flow_system = flow
  []
[]
[Materials]
  [damage]
    type = ADParsedMaterial
    coupled_variables = d
    property_name = force_d
    expression = ''' + force + '''
  []
  [flow]
    type = ADParsedMaterial
    coupled_variables = p
    property_name = force_p
    expression = p-0.3
  []
[]
[Kernels]
  [d]
    type = ADFractureWeakBalance
    variable = d
    local = force_d
  []
  [p]
    type = ADFractureWeakBalance
    variable = p
    local = force_p
  []
[]
[Bounds]
  [lower]
    type = ConstantBounds
    variable = bounds_dummy
    bounded_variable = d
    bound_type = lower
    bound_value = 0
  []
  [upper]
    type = ConstantBounds
    variable = bounds_dummy
    bounded_variable = d
    bound_type = upper
    bound_value = 1
  []
[]
[Preconditioning]
  [mechanics]
    type = SMP
    full = true
    nl_sys = mechanics
    petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'
    petsc_options_value = 'vinewtonrsls preonly lu mumps'
  []
  [flow]
    type = SMP
    full = true
    nl_sys = flow
    petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'
    petsc_options_value = 'newtonls preonly lu mumps'
  []
[]
[Convergence]
  [root]
    type = LeeWheelerSplitConvergence
    flow_system = flow
    absolute_tolerance = 1e-12
    max_iterations = 3
  []
[]
[Executioner]
  type = Transient
  system_names = 'flow mechanics'
  multi_system_fixed_point = true
  multi_system_fixed_point_convergence = root
  dt = 1
  end_time = 1
  abort_on_solve_fail = true
  nl_abs_tol = 1e-13
  nl_rel_tol = 1e-13
  nl_max_its = 10
[]
[Postprocessors]
  [d_mean]
    type = ElementAverageValue
    variable = d
  []
  [p_mean]
    type = ElementAverageValue
    variable = p
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
''')
        try:
            runner.run(app, deck, root / 'result', root, case,
                       dict(app=str(app), stage='active-bound stopping-norm diagnostic',
                            mpi_entrypoint_source=str(Path(__file__))))
        except RuntimeError:
            pass
        receipt = E / (case + '.json')
        run = json.loads(receipt.read_text())
        accepted = run['exit_code'] == 0 and len(run['history']) == 2
        values_correct = accepted and abs(float(run['history'][-1]['d_mean']) - expected) < 1e-12 and abs(float(run['history'][-1]['p_mean']) - .3) < 1e-12
        records.append(dict(label=label, expected_d=expected,
            expected_raw_force=-1. if label == 'upper' else 1., expected_VI_defect=0.,
            exit_code=run['exit_code'], ranks_verified=run['all_ranks_library_verified'],
            accepted=accepted, values_correct=values_correct))
        paths += [receipt, deck, root / (case + '.log')]
    assert sha(library) == digest
    output.write_text(json.dumps(dict(scope=__doc__,
        passed=all(r['values_correct'] and r['ranks_verified'] for r in records), records=records,
        library_sha256=digest, physical_fracture_validation=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, records, flush=True)


if __name__ == '__main__':
    main()
