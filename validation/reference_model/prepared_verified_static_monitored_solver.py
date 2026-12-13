"""Try the small-qualified monitored solver from a verified static equilibrium.

Preserve the original exact preparation-input and same-library guards. Fresh
phase inventories are initialized; the only loaded-input changes are the
qualified full-matrix linear solver options. Refined results require their
own true-residual, mass, work, domain and opening checks.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import mpi_case_runner
import prepared_verified_static_fields_r2 as entry
from replay_intrinsic_direct_solver_control import adapted_input


def main():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument('--solver-qualification', required=True)
    a, remaining = p.parse_known_args()
    E = Path('validation/evidence/reference-model')
    proof = E/(a.solver_qualification+'.json'); qualification = json.loads(proof.read_text())
    assert qualification['passed'] and qualification['small_MPI4_only']
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in qualification['bindings'].items(): assert sha(path) == digest, path
    old_run = mpi_case_runner.run

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['stage'] == 'coupled_loading'
        assert parameters['verified_static_field_manifest']
        assert mpi_case_runner.RANKS == 4
        original = deck.read_text()
        retained = runtime/'original-direct-loading-input.i'
        assert not retained.exists(); retained.write_text(original)
        deck.write_text(adapted_input(original, 'superlu_dist'))
        contract = runtime/'monitored-solver-input-contract.json'
        paths = [Path(__file__), Path(__file__).with_name('replay_intrinsic_direct_solver_control.py'),
                 proof, retained, deck]
        contract.write_text(json.dumps(dict(passed=True,
            scope='Original verified static transfer retained; only qualified linear solver options change.',
            static_preparation_input_guard_unchanged=True,
            physical_equations_changed=False, nonlinear_tolerances_changed=False,
            new_fluid_inventories=True, native_restart=False,
            bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
        params = dict(parameters, outer_linear_solver='fgmres', full_matrix_factor='superlu_dist',
            ksp_rtol=1e-11, ksp_atol=1e-16,
            small_solver_qualification=str(proof),small_solver_qualification_sha256=sha(proof),
            monitored_solver_input_contract=str(contract),monitored_solver_input_contract_sha256=sha(contract),
            monitored_solver_entrypoint=str(Path(__file__)),monitored_solver_entrypoint_sha256=sha(__file__))
        return old_run(app,deck,base,runtime,name,params)

    mpi_case_runner.run = run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__': main()
