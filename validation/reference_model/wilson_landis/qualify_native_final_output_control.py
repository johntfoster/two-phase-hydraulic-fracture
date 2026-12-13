"""Check that a new final-only writer reads the actual native solution.

The positive recovery deliberately specifies IC u=7 but must recover the
previous endpoint u=t/tau. A fresh run without recovery provides a genuine
negative control with u=7+t/tau. No copied history is used as the readout.
"""
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import numpy as np
from netCDF4 import Dataset
from compare_decoded_native_state import compare
from verify_kgd_bracket_prefix import sha


def main():
    root = Path('.agent-runtime/native-final-output-control-r1')
    positive_deck, positive_log = root/'control.i', root/'control.log'
    source = Path('.agent-runtime/reference-model/wilson-landis/KGD-native-sync-schedule-analytic-r1/seed/solution.e')
    positive = root/'decoded.e'
    checked = compare(source, positive)
    assert not re.search(r'^Time Step [1-9]', positive_log.read_text(errors='replace'), re.M)
    text = positive_deck.read_text()
    assert 'value = 7' in text
    negative = root/'decoded-without-recovery.e'
    assert not negative.exists()
    old = 'file_base = '+str((root/'decoded').resolve())
    new = 'file_base = '+str((root/'decoded-without-recovery').resolve())
    assert text.count(old) == 1
    deck = root/'without-recovery.i'
    deck.write_text(text.replace(old, new))
    app = Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    os.sched_setaffinity(0, {13})
    command = [str(Path(sys.prefix)/'bin/mpiexec'), '--bind-to', 'none', '-n', '1',
        str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(root/'without-recovery-history')]
    log = root/'without-recovery.log'
    with log.open('x') as stream:
        run = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=60,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
    assert run.returncode == 0
    rejected = False
    try:
        compare(source, negative)
    except AssertionError:
        rejected = True
    assert rejected
    with Dataset(positive) as a, Dataset(negative) as b:
        displacement = np.asarray(b['vals_nod_var1'][:])-np.asarray(a['vals_nod_var1'][:])
    np.testing.assert_allclose(displacement, 7, rtol=0, atol=1e-12)
    paths = [Path(__file__), Path(__file__).with_name('compare_decoded_native_state.py'),
        source, positive_deck, positive_log, root/'command.json', positive,
        deck, log, negative, app, app.parent/'lib/libfour_phase_fracture-opt.so.0']
    output = Path('validation/evidence/reference-model/native-final-output-positive-negative-r1.json')
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, native_positive=checked,
        conflicting_initial_condition=7, no_recovery_negative_rejected=True,
        actual_fresh_field_difference=displacement.tolist(), negative_command=command,
        negative_exit_code=run.returncode, physical_fracture_validation=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
