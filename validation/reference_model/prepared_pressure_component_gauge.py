"""Control an equivalent pressure representative in the sealed water problem.

Keep the same physical EG trial/test space, material and centered fluxes.
Pin the continuous pressure component at one corner and retain all P0 mass
rows. Fresh loading is required; do not reuse a mean-multiplier native state.
See references/notes/eg-pressure-component-gauge.md before interpreting results.
"""
from pathlib import Path
import hashlib
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_scalar_last_compliant_fracture as entry


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run
    def render(parts, tail):
        if 'pw' in parts['Variables']:
            assert 'sg' not in parts['Variables'], 'This control is restricted to single water.'
            assert parts['Variables']['pressure_gauge']['family'] == 'SCALAR'
            assert parts['Kernels']['pressure_gauge']['type'] == 'ScalarLagrangeMultiplier'
            assert parts['ScalarKernels']['pressure_gauge']['type'] == 'AverageValueConstraint'
            assert not any(value.get('variable') == 'pw' for value in parts['BCs'].values())
            del parts['Variables']['pressure_gauge']
            del parts['Kernels']['pressure_gauge']
            del parts['ScalarKernels']['pressure_gauge']
            last = next(reversed(parts['Mesh']))
            parts['Mesh']['pressure_component_anchor'] = dict(type='BoundingBoxNodeSetGenerator',
                input=last, new_boundary='pressure_component_anchor',
                bottom_left="'-1e-10 -1e-10 0'", top_right="'1e-10 1e-10 0'")
            parts['BCs']['pressure_component_anchor'] = dict(type='DirichletBC', variable='pw',
                boundary='pressure_component_anchor', value=0)
            parts['Postprocessors']['pressure_gauge'] = dict(type='FunctionValuePostprocessor',
                function="'0'", execute_on="'INITIAL TIMESTEP_END'")
        return old_render(parts, tail)
    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        note = Path('references/notes/eg-pressure-component-gauge.md')
        params = dict(parameters, pressure_decomposition_gauge='continuous component zero at corner',
            pressure_gauge_postprocessor_is_diagnostic_zero=True,
            physical_pressure_essential_condition_added=False,
            pressure_trial_test_space_unchanged=True,
            pressure_gauge_equivalence_note=str(note),
            pressure_gauge_equivalence_note_sha256=hashlib.sha256(note.read_bytes()).hexdigest(),
            previous_mpi_entrypoint_source=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source), mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return old_run(app, deck, base, runtime, name, params)
    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__': main()
