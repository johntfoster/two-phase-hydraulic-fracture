"""Run direct or damage-projected accelerated split controls of prepared KGD fields.

This is solver qualification, not a small-mesh KGD validation. Physical
residuals, initial fields, row scaling and the time interval are preserved.
The split adds only the vanishing pressure-iterate term and checks the
original coupled residual before accepting the time step.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import types
import mpi_case_runner as runner
from flow_mechanics_split_input import convert


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-input', type=Path, required=True)
    p.add_argument('--app', type=Path, required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--split', action='store_true')
    p.add_argument('--stabilization', type=float, default=1.6)
    p.add_argument('--check-input', action='store_true')
    p.add_argument('--accelerated', action='store_true')
    p.add_argument('--mechanics-absolute-tolerance', type=float, default=1e-17)
    p.add_argument('--mechanics-relative-tolerance', type=float, default=1e-16)
    p.add_argument('--cpu', type=int, default=4)
    a = p.parse_args()
    source = json.loads(a.source_input.read_text())
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    original = Path(source['deck'])
    assert sha(original) == source['deck_sha256']
    params = dict(source['parameters'])
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/a.name
    assert not runtime.exists()
    runtime.mkdir()
    text = original.read_text()
    stepper = re.search(r'^  \[TimeStepper\]\n.*?^  \[\]\n', text, re.M|re.S)
    assert stepper
    dt = params['dt']
    text = text[:stepper.start()]+'  [TimeStepper]\n    type = ConstantDT\n    dt = '+repr(dt)+'\n  []\n'+text[stepper.end():]
    text, n = re.subn(r'^  nl_abs_tol = .+$', '  nl_abs_tol = 1e-13', text, flags=re.M)
    assert n == 1
    partition = None
    if a.split:
        text, partition = convert(text, a.stabilization)
        if a.accelerated:
            text = text.replace('type = FlowMechanicsSplitLag', 'type = AcceleratedFlowMechanicsSplitLag')
            text = text.replace('type = FlowMechanicsSplitConvergence', 'type = DamageProjectedAcceleratedSplitConvergence\n    damage_system = mechanics')
        assert a.mechanics_absolute_tolerance > 0 and a.mechanics_relative_tolerance > 0
        pattern = r'^  \[mechanics\]\n.*?^  \[\]\n'
        m = re.search(pattern, text, re.M|re.S)
        assert m
        old = m[0]
        new = old.replace("-snes_linesearch_type'", "-snes_linesearch_type -snes_atol -snes_rtol'")
        new = new.replace(" bt'", " bt %s %s'" % (a.mechanics_absolute_tolerance, a.mechanics_relative_tolerance))
        assert new != old
        text = text[:m.start()]+new+text[m.end():]
        text, count = re.subn(r'^  dtmin = .+$', '  dtmin = '+repr(dt), text, flags=re.M)
        assert count == 1
    deck = runtime/'flow.i'
    deck.write_text(text)
    params.update(name=a.name, app=str(a.app.resolve()), mpi_entrypoint_source=str(Path(__file__).resolve()),
        time_stepper='ConstantDT', nl_abs_tol=1e-13, split_solver=a.split, split_accelerated=a.accelerated, split_projected_damage=a.accelerated,
        split_partition=partition, split_stabilization=a.stabilization if a.split else 0.,
        split_original_residual_tolerance=1e-12 if a.split else None,
        scientific_equations_changed=False,
        mechanics_inner_absolute_tolerance=a.mechanics_absolute_tolerance,
        mechanics_inner_relative_tolerance=a.mechanics_relative_tolerance)
    contract = runtime/'input-control.json'
    contract.write_text(json.dumps(dict(scope=__doc__, parameters=params,
        input_sha256=sha(deck), source_input=str(a.source_input),
        source_input_sha256=sha(a.source_input), original_physical_rows_unchanged=True), indent=2)+'\n')
    params['physical_case_manifest'] = str(contract)
    os.sched_setaffinity(0, {a.cpu})
    if a.check_input:
        command = [str(a.app.resolve()), '-i', str(deck), '--check-input']
        with (runtime/'check-input.log').open('x') as f:
            code = subprocess.run(command, stdout=f, stderr=subprocess.STDOUT).returncode
        print(runtime/'check-input.log', code, flush=True)
        raise SystemExit(code)
    launcher = Path(sys.prefix)/'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher), '--version'], text=True)
    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = [str(launcher), '--bind-to', 'none', *command[1:]]
        return subprocess.Popen(command, **kwargs)
    runner.RANKS = 1
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    runner.run(a.app, deck, Path('build/reference-model/wilson-landis')/a.name,
               runtime, a.name, params)


if __name__ == '__main__':
    main()
