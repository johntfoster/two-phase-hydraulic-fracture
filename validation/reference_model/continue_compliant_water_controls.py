"""Audited water restart with explicit time and factor-workspace controls.

Retain the source's material, mesh, loads, quadrature and accuracy tolerances.
Restart only from a fully audited successful source. The candidate needs its
own mass/work/domain and timestep checks before any propagation claim.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

import continue_audited_compliant_water as entry
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--dt',type=float,required=True)
    parser.add_argument('--factor-workspace-percent',type=int,default=100)
    parser.add_argument('--factor-cap-mb',type=int,default=4096)
    own,remaining = parser.parse_known_args()
    assert own.dt>0 and 20<=own.factor_workspace_percent<=400
    assert 128<=own.factor_cap_mb<=4096
    old_restart,old_run = entry.restart_input,mpi_case_runner.run

    def decorate_parameters(previous):
        source = Path(__file__).resolve()
        return dict(previous,dt=own.dt,reset_native_dt=True,
                    preceding_control_entrypoint=previous['mpi_entrypoint_source'],
                    mpi_entrypoint_source=str(source),
                    mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    mumps_workspace_percent=own.factor_workspace_percent,
                    mumps_factor_cap_mb=own.factor_cap_mb,mumps_diagnostic_verbosity=2,
                    material_and_viscosities_changed=False,
                    candidate_time_control_accuracy_verified=False)

    def update_control(path,updated):
        record = json.loads(path.read_text())
        record['parameters'] = updated
        record['control_adapter_scope'] = __doc__
        record['explicit_time_step_reset'] = True
        path.write_text(json.dumps(record,indent=2)+'\n')

    def restart(*values):
        text = old_restart(*values)
        assert '[TimeStepper]' not in text
        text,count = re.subn(r'^  dt = .*$',f'  dt = {own.dt:.17g}',text,flags=re.M)
        assert count==1
        text = text.replace('[Executioner]\n','[Executioner]\n  reset_dt = true\n')
        names = "  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
        options = "  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
        assert text.count(names)==text.count(options)==1
        text = text.replace(names,names[:-1]+" -mat_mumps_icntl_14 -mat_mumps_icntl_23 -mat_mumps_icntl_4'")
        text = text.replace(options,options[:-1]+f" {own.factor_workspace_percent} {own.factor_cap_mb} 2'")
        return text

    def run(app,deck,base,runtime,name,parameters):
        updated = decorate_parameters(parameters)
        update_control(runtime/'input-control.json',updated)
        return old_run(app,deck,base,runtime,name,updated)

    entry.restart_input,mpi_case_runner.run = restart,run
    sys.argv = [sys.argv[0],*remaining]
    entry.main()
    if '--input-only' in remaining:
        name = remaining[remaining.index('--name')+1]
        path = Path('.agent-runtime/reference-model')/name/'input-control.json'
        update_control(path,decorate_parameters(json.loads(path.read_text())['parameters']))


if __name__=='__main__':
    main()
