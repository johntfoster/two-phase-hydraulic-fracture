"""Two-block solid/damage and coupled gas-water fluid memory control.

Keep velocity and pressure together in the fluid factor after the flat
three-block candidate fails its small iteration gate. Move displacement and
damage into the other factor. Retain full/selfp Schur composition, true
linear convergence, scalar-last declaration order and all physical rows.
Small qualification and refined memory feasibility are required separately.
"""
from pathlib import Path
import hashlib
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_scalar_last_two_fluid_vi_fracture as entry


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            assert all(name in parts['Variables'] for name in ['vgx', 'vgy', 'sg', 'saturation_cell', 'saturation_gauge'])
            index = tail.index('[Preconditioning]\n')
            block = tail[index:]
            for old, new in [
                ("splitting = 'mechanical pressure'", "splitting = 'solid fluid'"),
                ('    [mechanical]\n', '    [solid]\n'),
                ('    [pressure]\n', '    [fluid]\n'),
                ("vars = 'ux uy vgx vgy vwx vwy d'", "vars = 'ux uy d'"),
                ("vars = 'pw pressure_cell pressure_gauge sg saturation_cell saturation_gauge'", "vars = 'vgx vgy vwx vwy pw pressure_cell pressure_gauge sg saturation_cell saturation_gauge'"),
            ]:
                assert block.count(old) == 1, old
                block = block.replace(old, new)
            assert "petsc_options_value = 'full selfp'" in block
            tail = tail[:index]+block
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters, solver_blocks=['solid_damage', 'gas_water_velocity_pressure_saturation'],
                      block_composition='flat full/selfp Schur', small_memory_control_qualified=False,
                      physical_equations_changed=False, refined_memory_feasibility_verified=False,
                      preceding_solid_fluid_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__':
    main()
