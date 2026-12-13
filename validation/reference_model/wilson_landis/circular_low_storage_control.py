"""Same finite material with a documented positive-matrix-storage limit.

Porosity and intact Biot coefficient are selected through the existing inputs.
Keep the drained exterior and incompressible-water benchmark. Report derived
storage using the actual floating-point material data, rather than subtracting
nominal Biot and porosity values. No physical object or residual changes here.
"""
from pathlib import Path
import hashlib
import json
import circular_energy_scaled_iteration_control as entry
import circular_kgd as workflow
import mpi_case_runner


def main():
    old_decks, old_run = workflow.decks, mpi_case_runner.run

    def decks(runtime, args):
        parts, tail, p = old_decks(runtime, args)
        assert p['water_bulk'] == 0 and p['exterior_state'] == 'drained'
        B = 1-p['K']/p['K_s']
        porosity = 1-p['reference_solid_fraction']
        c = (p['reference_solid_fraction']-p['K']/p['K_s'])/p['K_s']
        assert B > porosity > 0 and c > 0
        p.update(nominal_intact_B=p['intact_B'], nominal_reference_storage=p['reference_storage'],
                 actual_reference_porosity=porosity, intact_B=B, reference_storage=c)
        Ku = p['K']+B*B/c
        nu = (3*Ku-2*p['G'])/(2*(3*Ku+p['G']))
        Eu = 9*Ku*p['G']/(3*Ku+p['G'])
        p.update(undrained_bulk=Ku, undrained_nu=nu, undrained_Eprime=Eu/(1-nu*nu),
                 low_storage_scope=__doc__, no_leakoff_limit_verified=False)
        return parts, tail, p

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['beta_s'] == 0 and parameters['grain_compliance_choice'] == 'explicit_zero'
        source = Path(__file__).resolve()
        paths = [source, Path(entry.__file__), Path(workflow.__file__)]
        sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
        manifest = runtime/'low-storage-control.json'
        assert not manifest.exists()
        manifest.write_text(json.dumps(dict(scope=__doc__,
            nominal_B=parameters['nominal_intact_B'], actual_B=parameters['intact_B'],
            actual_porosity=parameters['actual_reference_porosity'],
            actual_reference_storage=parameters['reference_storage'],
            compiled_equations_changed=False, no_leakoff_limit_verified=False,
            bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
        p = dict(parameters, physical_case_manifest=str(manifest),
                 physical_case_manifest_sha256=sha(manifest),
                 preceding_low_storage_mpi_entrypoint=parameters['mpi_entrypoint_source'],
                 mpi_entrypoint_source=str(source), mpi_entrypoint_sha256=sha(source))
        return old_run(app, deck, base, runtime, name, p)

    workflow.decks, mpi_case_runner.run = decks, run
    entry.main()


if __name__ == '__main__':
    main()
