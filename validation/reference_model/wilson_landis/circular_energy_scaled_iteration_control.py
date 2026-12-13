"""Use the qualified energy-based damage-row scale in a fresh matched run.

Retain the finite material and printed-trace apparent-viscosity benchmark.
The existing iteration-target driver requires independent equilibrium and
admissibility gates. Only a positive damage-row multiplier changes here;
common saved-state damage, mass and work gates remain required.
"""
from pathlib import Path
import copy
import hashlib
import circular_iteration_target_control as entry
import mpi_case_runner
import circular_kgd as workflow


def main():
    original_decks, original_run = workflow.decks, mpi_case_runner.run

    def decks(runtime, args):
        parts, tail, parameters = original_decks(runtime, args)
        before = copy.deepcopy(parts)
        old = parts['Variables']['d']['scaling']
        new = max(old, 1e-5/parameters['Gc'])
        assert new >= old > 0
        parts['Variables']['d']['scaling'] = new
        restored = copy.deepcopy(parts)
        restored['Variables']['d']['scaling'] = old
        assert restored == before
        parameters['residual_row_scaling']['d'] = new
        parameters.update(damage_energy_row_rule='max(old_scale,1e-5/Gc)',
                          previous_damage_row_scale=old,
                          actual_damage_row_scale=new,
                          physical_objects_unchanged_by_row_control=True)
        return parts, tail, parameters

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['beta_s'] == 0 and parameters['grain_compliance_choice'] == 'explicit_zero'
        assert parameters['physical_objects_unchanged_by_row_control']
        source = Path(__file__).resolve()
        params = dict(parameters, energy_row_entrypoint=str(source),
                      energy_row_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      preceding_energy_row_mpi_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return original_run(app, deck, base, runtime, name, params)

    workflow.decks, mpi_case_runner.run = decks, run
    entry.main()


if __name__ == '__main__':
    main()
