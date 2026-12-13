"""Use the qualified fluid pivot threshold in a bounded refined-water trial.

Retain the successful physical preparation and the existing fluid4/100-percent
workspace control. Change only the fluid threshold after small MPI2 and serial
field, true-residual and independent balance qualification.
"""
from pathlib import Path
import hashlib
import json
import re
import mpi_case_runner
import replay_solid_fluid_a11_fluid4_solver_input as entry


def main():
    proof_path = Path('provenance/fluid-pivot0p001-small-water-qualification-20261207-r1.json')
    proof = json.loads(proof_path.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert proof['passed'] and proof['fluid_MUMPS_CNTL1'] == .001
    assert proof['serial_and_MPI2_qualified']
    for p,digest in proof['bindings'].items():
        assert sha(p) == digest,p
    original_run = mpi_case_runner.run

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['grain_compliance_choice'] == 'physical'
        assert parameters['beta_s'] == 1/parameters['material']['K_s']
        assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == proof['library_sha256']
        text = deck.read_text()
        previous = Path('.agent-runtime/reference-model/physical-water-normal8-solid-fluid-a11-fluid4-r1/flow.i')
        assert text == previous.read_text(), 'Require the original fluid4 solver input before the single-option change.'
        match = re.search(r'^    \[fluid\]\n.*?^    \[\]\n',text,re.M|re.S)
        assert match and '-mat_mumps_cntl_1' not in match[0]
        assert match[0].count("-mat_mumps_icntl_4'") == 1
        assert match[0].count("mumps 100 4096 2'") == 1
        replacement = match[0].replace("-mat_mumps_icntl_4'", "-mat_mumps_icntl_4 -mat_mumps_cntl_1'")
        replacement = replacement.replace("mumps 100 4096 2'", "mumps 100 4096 2 0.001'")
        changed = text[:match.start()]+replacement+text[match.end():]
        assert changed.replace(replacement,match[0]) == text
        deck.write_text(changed)
        parameters.update(fluid_MUMPS_CNTL1=.001,
            mumps_block_workspace_percent=dict(solid_damage=100,fluid=100),
            pivot_threshold_small_qualification=str(proof_path),
            preceding_pivot_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(Path(__file__).resolve()),
            mpi_entrypoint_sha256=sha(__file__),refined_solver_and_opening_qualified=False)
        manifest = runtime/'input-control.json'
        record = json.loads(manifest.read_text())
        record.update(parameters=parameters,deck_sha256=sha(deck),
            exact_fluid4_input_before_pivot_change=True,
            only_fluid_pivot_threshold_differs_from_fluid4=True,
            bindings={str(p):sha(p) for p in [Path(__file__),proof_path,previous,deck]})
        manifest.write_text(json.dumps(record,indent=2)+'\n')
        parameters['physical_case_manifest'] = str(manifest)
        return original_run(app,deck,base,runtime,name,parameters)

    mpi_case_runner.run = run
    entry.main()


if __name__ == '__main__':
    main()
