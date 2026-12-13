"""Prepare a matched one-step quadrature diagnostic from accepted fields.

The same finite material, loading, bounds and nonlinear tolerances are used.
The accepted final fields supply a Newton guess, never a prescribed solution.
This short-interval experiment does not replace a full refined history.
"""
from pathlib import Path
import copy
import json
import re
import sys
from netCDF4 import Dataset
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    base_path = E/'KGD-coarse-coupled-quadrature-field-source-r2-input.json'
    base = checked(base_path)
    assert base['target_MPI_ranks'] == 2
    source = base['source_case']
    field = B/(source+'.e')
    index = base['selected_source_index']
    with Dataset(field) as f:
        start, end = map(float, f['time_whole'][index:index+2])
    before = Path(base['deck']).read_text()
    executioner = section(before, 'Executioner')
    assert '  num_steps = 0\n' in executioner and '[Predictor]' not in executioner
    assert 'order = FIFTH' in executioner
    changed = executioner.replace('  num_steps = 0\n', '  num_steps = 1\n')
    changed, count = re.subn(r'^  end_time = .*$', '  end_time = '+repr(end), changed, flags=re.M)
    assert count == 1
    # Retain the source TimeSequenceStepper: the first future time is the
    # same accepted endpoint. Only the nonlinear initial guess is imported.
    predictor = ('  [Predictor]\n    type = KGDSavedStatePredictor\n    scale = 1\n'
        '    source_exodus = '+str(field.resolve())+'\n'
        '    source_timestep = '+str(index+2)+'\n  []\n')
    changed = changed[:-3]+predictor+'[]\n'
    common = before.replace(executioner, changed)
    adapter = E/'KGD-saved-state-replay-source-r2.json'
    assert checked(adapter)['canonical_materials_unchanged']
    paths = [Path(__file__), base_path, Path(base['deck']), field, adapter]
    names = []
    for order, points in [('FIFTH',3), ('NINTH',5)]:
        name = 'KGD-coarse-coupled-q'+str(points)+'-step-r4'
        root = Path('.agent-runtime/reference-model/wilson-landis')/name
        output = E/(name+'-input.json')
        assert not root.exists() and not output.exists()
        old_rule = '  [Quadrature]\n    order = FIFTH\n'
        new_rule = '  [Quadrature]\n    order = '+order+'\n'
        assert common.count(old_rule) == 1
        text = common.replace(old_rule, new_rule)
        assert text.replace(new_rule, old_rule) == common
        for title in ['Materials','Kernels','DGKernels','BCs','Bounds','ScalarKernels',
                      'DiracKernels','UserObjects','AuxKernels','Functions','Postprocessors',
                      'Dampers','Outputs']:
            assert section(text,title) == section(before,title), title
        root.mkdir()
        deck = root/'flow.i'
        deck.write_text(text)
        p = copy.deepcopy(base['parameters'])
        p.update(name=name, stage='coupled_loading', start=start,end=end,mpi_ranks=2,
            app=str(Path('.agent-runtime/kgd-saved-state-replay-cohort-r2/moose_app/four_phase_fracture-opt').resolve()),
            quadrature_order=order,quadrature_points_per_axis=points,
            zero_new_advances_required=False,known_target_guess_only=True,
            new_physical_prediction=True,quadrature_sensitivity_control=True,
            physical_case_manifest=str(output),mpi_entrypoint_source=str(Path(__file__)))
        output.write_text(json.dumps(dict(scope=__doc__,parameters=p,deck=str(deck),
            source_case=source,initial_index=index,target_index=index+1,
            target_MPI_ranks=2,cpus=[0,1],wall_budget_seconds=1800,
            physics_and_nonlinear_tolerances_unchanged=True,
            initial_primary_DOFs_require_exact_check=True,
            full_history_quadrature_convergence_verified=False,
            bindings={str(path):sha(path) for path in [*paths,deck]}),indent=2)+'\n')
        names.append(name)
    plan = E/'KGD-coarse-coupled-quadrature-step-r4-plan.json'
    assert not plan.exists()
    plan.write_text(json.dumps(dict(scope=__doc__,cases=names,
        source_case=source,physical_interval=[start,end],cpus=[0,1],
        hypotheses=[
            'The measured elastic integration sensitivity changes the coupled pressure or displacement traces.',
            'The solution compensates and its pressure is insensitive despite the fixed-field energy difference.'
        ],control='Three-point case must reproduce the accepted endpoint before interpreting the five-point case.',
        observables=['inlet pressure','half-damage length','reference-height displacement traces','independent primary DOFs','native checkpoint replay'],
        stopping_condition='Stop on execution, initial-state, baseline agreement or native-replay failure; preserve all records. No production promotion.',
        wall_budget_per_case_seconds=1800,resource_guard='Wait until the current four-rank owner and its ranks are terminal.',
        physical_acceptance_claimed=False,full_history_convergence_claimed=False,
        bindings={str(path):sha(path) for path in [*paths,*[E/(n+'-input.json') for n in names]]}),indent=2)+'\n')
    print(plan,flush=True)


if __name__ == '__main__':
    main()
