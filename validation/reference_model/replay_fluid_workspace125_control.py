"""Qualify a bounded workspace increase after the refined MUMPS -9 failure.

Keep the qualified fluid pivot threshold .001, material, mesh, loads and all
nonlinear/true-residual tolerances. Increase only fluid ICNTL14 from100 to125.
The small replay does not establish refined factorization capacity.
"""
from pathlib import Path
import hashlib
import json
import re
import mpi_case_runner
import replay_fluid_pivot_control as entry


def main():
    original_run = mpi_case_runner.run
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    diagnosis = Path('validation/evidence/reference-model/physical-water-normal8-fluid-pivot0p001-r1-terminal-real-workspace-r1.json')
    record = json.loads(diagnosis.read_text())
    assert record['INFOG1'] == -9 and not record['forced_flow_step_accepted']
    for p, h in record['bindings'].items(): assert sha(p) == h, p

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['fluid_MUMPS_CNTL1'] == .001
        text = deck.read_text()
        match = re.search(r'^    \[fluid\]\n.*?^    \[\]\n', text, re.M | re.S)
        assert match and match[0].count('mumps 100 2048 ') == 1
        replacement = match[0].replace('mumps 100 2048 ', 'mumps 125 2048 ')
        changed = text[:match.start()]+replacement+text[match.end():]
        assert changed.replace(replacement, match[0]) == text
        deck.write_text(changed)
        parameters.update(fluid_MUMPS_ICNTL14=125,
                          preceding_workspace_entrypoint=parameters['mpi_entrypoint_source'],
                          mpi_entrypoint_source=str(Path(__file__).resolve()),
                          mpi_entrypoint_sha256=sha(__file__),
                          refined_factorization_capacity_verified=False)
        manifest = Path(parameters['physical_case_manifest'])
        bound = json.loads(manifest.read_text())
        bound['parameters'] = parameters
        bound['bindings'].update({str(deck): sha(deck), str(Path(__file__)): sha(__file__), str(diagnosis): sha(diagnosis)})
        bound['workspace_change'] = 'Only fluid ICNTL14 changes from100 to125 after the qualified .001 pivot-threshold generation.'
        manifest.write_text(json.dumps(bound, indent=2)+'\n')
        return original_run(app, deck, base, runtime, name, parameters)

    mpi_case_runner.run = run
    entry.main()


if __name__ == '__main__':
    main()
