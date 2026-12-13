"""Test the full projected Newton step after the measured line-search plateau.

Retain the original preparation driver's material/library, initialization,
physical inputs and exact input preflight. Transform the solver option before
that preflight is generated or checked. Original physical acceptance gates
remain mandatory after a successful solve.
"""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
import mpi_case_runner as runner
import prepare_localwell_opening_refinement_r2 as preparation
from verify_kgd_bracket_prefix import checked, sha


def main():
    argv = sys.argv[1:]
    name = argv[argv.index('--name') + 1]
    input_only = '--input-only' in argv
    E = Path('validation/evidence/reference-model')
    source_path = E / 'localwell-normal-level658-preparation-r1-prepare.json'
    source = checked(source_path)
    assert source['exit_code'] != 0 and source['all_ranks_library_verified']
    original = Path(source['command'][source['command'].index('-i') + 1])
    assert sha(original) == source['input_sha256']
    diagnostic = E / 'localwell-normal658-late-tangent-r1-diagnostic-r1.json'
    branch = E / 'localwell-normal658-late-tangent-r1-branch-crossings-r1.json'
    assert checked(diagnostic)['diagnostic_completed'] and checked(branch)['analysis_completed']
    if not input_only:
        assert '--preflight' in argv
        preflight = argv[argv.index('--preflight') + 1]
        control = E / (preflight.removesuffix('-input-only') + '-vi-control-r1.json')
        assert checked(control)['passed']
    # The existing driver installs its physics/preflight guard before calling
    # entry.main. Install this transformation outside that guard, so both the
    # input-only and actual decks are checked after the same solver change.
    entry_main = preparation.entry.main

    def entry():
        guarded_run = runner.run

        def run(app, deck, base, runtime, case, parameters):
            before = deck.read_text()
            assert before == original.read_text(), 'Only the solver may differ from the stopped target.'
            old = "petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'\n  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
            new = "petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -snes_linesearch_type'\n  petsc_options_value = 'vinewtonrsls preonly lu mumps basic'"
            assert before.count(old) == 1 and new not in before
            changed = before.replace(old, new)
            assert changed.replace(new, old) == before
            deck.write_text(changed)
            parameters = dict(parameters, preparation_vi_solver='vinewtonrsls', preparation_line_search='basic',
                preceding_mpi_entrypoint_source=parameters.get('mpi_entrypoint_source'),
                mpi_entrypoint_source=str(Path(__file__)),
                solver_control_source=str(Path(__file__)), solver_control_sha256=sha(__file__))
            return guarded_run(app, deck, base, runtime, case, parameters)

        runner.run = run
        return entry_main()

    preparation.entry.main = entry
    preparation.main()
    if input_only:
        input_path = E / (name + '-input-only.json')
        config = checked(input_path)
        assert config['input_prepared'] and not config['application_executed']
        assert config['parameters']['preparation_line_search'] == 'basic'
        deck = Path(config['deck'])
        assert deck.read_text().replace(" -snes_linesearch_type'", "'").replace("mumps basic'", "mumps'") == original.read_text()
        output = E / (name + '-vi-control-r1.json')
        assert not output.exists()
        output.write_text(json.dumps(dict(scope=__doc__, passed=True,
            application_executed=False, whole_input_difference='Only the projected Newton line search: basic',
            physical_parameters_bounds_and_tolerances_unchanged=True,
            original_preflight_guard_retained=True,
            bindings={str(p): sha(p) for p in [Path(__file__), input_path, deck,
                source_path, original, diagnostic, branch]}), indent=2) + '\n')
        print(output, flush=True)


if __name__ == '__main__':
    main()
