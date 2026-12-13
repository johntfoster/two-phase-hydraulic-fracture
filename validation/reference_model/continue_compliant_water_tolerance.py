"""One-interval nonlinear accuracy control, retaining independent balance gates.

Vary only the absolute Newton tolerance on top of the explicit time/workspace
controls. Do not adopt this candidate from successful execution alone: compare
its saved state and all independent ledgers with the strict source evidence.
The reference source must still be a fully audited successful checkpoint.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

import continue_audited_compliant_water as native
import continue_compliant_water_controls as entry
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--nl-abs-tol',type=float,required=True)
    own,remaining = parser.parse_known_args()
    assert 1e-14<=own.nl_abs_tol<=1e-9
    old_restart,old_run = native.restart_input,mpi_case_runner.run

    def restart(*values):
        text = old_restart(*values)
        text,count = re.subn(r'^  nl_abs_tol = .*$',f'  nl_abs_tol = {own.nl_abs_tol:.17g}',text,flags=re.M)
        assert count==1
        return text

    def decorate(previous):
        source = Path(__file__).resolve()
        return dict(previous,nonlinear_absolute_tolerance=own.nl_abs_tol,
                    tolerance_control_scope=__doc__,
                    preceding_tolerance_entrypoint=previous['mpi_entrypoint_source'],
                    mpi_entrypoint_source=str(source),
                    mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    independent_mass_work_domain_gates_relaxed=False,
                    nonlinear_accuracy_control_accepted=False)

    def update_control(path,updated):
        data = json.loads(path.read_text())
        data['parameters'] = updated
        data['nonlinear_tolerance_control_scope'] = __doc__
        path.write_text(json.dumps(data,indent=2)+'\n')

    def run(app,deck,base,runtime,name,parameters):
        updated = decorate(parameters)
        update_control(runtime/'input-control.json',updated)
        return old_run(app,deck,base,runtime,name,updated)

    native.restart_input,mpi_case_runner.run = restart,run
    sys.argv = [sys.argv[0],*remaining]
    entry.main()
    if '--input-only' in remaining:
        name = remaining[remaining.index('--name')+1]
        path = Path('.agent-runtime/reference-model')/name/'input-control.json'
        update_control(path,decorate(json.loads(path.read_text())['parameters']))


if __name__=='__main__':
    main()
