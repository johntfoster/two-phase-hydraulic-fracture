"""Declare both capillary representation gauges after all spatial variables.

The pinned SystemBase scaling interface consumes spatial fields followed by
scalars. Preserve each variable definition and every physical equation, but
make declaration order agree with that interface. Use fresh initial systems;
do not reorder degrees of freedom inside an existing native restart.
"""
from pathlib import Path
import hashlib
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_two_fluid_gauged_vi_schur_fracture as entry


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        variables = parts['Variables']
        scalar = lambda value: value.get('family') == 'SCALAR'
        ordered = {key: value for key, value in variables.items() if not scalar(value)}
        ordered.update({key: value for key, value in variables.items() if scalar(value)})
        assert set(ordered) == set(variables)
        assert all(ordered[key] == value for key, value in variables.items())
        parts['Variables'] = ordered
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters, scalar_constraints_declared_last=True,
                      native_restart_variable_order_changed=False,
                      physical_equations_changed=False,
                      preceding_scalar_order_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      scalar_order_scope=__doc__)
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__':
    main()
