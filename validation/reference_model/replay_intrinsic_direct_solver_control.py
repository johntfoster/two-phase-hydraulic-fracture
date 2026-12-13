"""Replay a qualified intrinsic-flow input with a monitored full-matrix solve.

Only linear solver options change. Original preparation, material, residuals,
bounds, nonlinear tolerances and loading remain byte-identical. This small
control must pass field, true-residual and independent physics gates before
refined adoption. It does not diagnose the cause of a nonfinite fine update.
"""
from pathlib import Path
import argparse
import hashlib
import json

import mpi_case_runner


def adapted_input(text, factor):
    replacements = [
        ("petsc_options = '-snes_linesearch_monitor'",
         "petsc_options = '-snes_linesearch_monitor -ksp_monitor_true_residual -ksp_converged_reason -ksp_error_if_not_converged'"),
        ("petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'",
         "petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -ksp_norm_type -ksp_rtol -ksp_atol -ksp_max_it'"),
        ("petsc_options_value = 'vinewtonrsls preonly lu mumps'",
         "petsc_options_value = 'vinewtonrsls fgmres lu "+factor+" unpreconditioned 1e-11 1e-16 100'")]
    original = text
    for before, after in replacements:
        assert text.count(before) == 1, before
        text = text.replace(before, after)
    restored = text
    for before, after in reversed(replacements):
        assert restored.count(after) == 1
        restored = restored.replace(after, before)
    assert restored == original
    return text


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source'); p.add_argument('--name', required=True)
    p.add_argument('--ranks', type=int, required=True)
    p.add_argument('--factor', choices=['mumps', 'superlu_dist'], default='superlu_dist')
    a = p.parse_args(); assert a.ranks > 0
    E = Path('validation/evidence/reference-model')
    source = E/(a.source+'.json'); old = json.loads(source.read_text())
    gate = E/(a.source+'-audits-r1-execution.json'); audit = json.loads(gate.read_text())
    assert old['exit_code'] == 0 and old['all_ranks_library_verified']
    assert audit['passed'] and len(audit['stages']) == 8
    assert old['parameters']['stage'] == 'coupled_loading'
    assert old['parameters']['material_interface'] == 'one_solid_s_g_w'
    assert not old['parameters']['matched']
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in old['bindings'].items(): assert sha(path) == digest, path
    for row in audit['stages']:
        record = json.loads(Path(row['receipt']).read_text())
        for path, digest in record.get('bindings', {}).items(): assert sha(path) == digest, path
        if row['label'] == 'damage-ledger': assert record['normal_cone_ledger_passed']
        elif row['label'] != 'mechanical': assert record['passed']
    original = Path('.agent-runtime/reference-model')/a.source/'flow.i'
    assert sha(original) == old['input_sha256']
    runtime = Path('.agent-runtime/reference-model')/a.name; runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'; deck.write_text(adapted_input(original.read_text(), a.factor))
    contract = runtime/'solver-input-contract.json'
    contract.write_text(json.dumps(dict(passed=True,source_case=a.source,
        input_equal_after_restoring_only_linear_solver_options=True,
        physical_equations_changed=False, nonlinear_tolerances_changed=False,
        factor=a.factor, outer_solver='fgmres',
        bindings={str(p):sha(p) for p in [Path(__file__),source,gate,original,deck]}),indent=2)+'\n')
    parameters = dict(old['parameters'], name=a.name, solver_control_source=a.source,
        solver_control_source_receipt_sha256=sha(source), ksp_rtol=1e-11, ksp_atol=1e-16,
        full_matrix_factor=a.factor, outer_linear_solver='fgmres',
        solver_control_input_contract=str(contract),solver_control_input_contract_sha256=sha(contract))
    app = Path(parameters['app']).resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == old['library_sha256']
    mpi_case_runner.RANKS = a.ranks
    mpi_case_runner.run(app, deck, Path('build/reference-model')/a.name,
                        runtime, a.name, parameters)


if __name__ == '__main__': main()
