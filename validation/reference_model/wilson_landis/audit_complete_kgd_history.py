"""Run the original six physical audits with the actual final damage lower bound.

The final state's lower bound is the preceding saved accepted state. The
separate complete-history audit retains every earlier damage interval.
All numerical audit expressions and physical thresholds remain unchanged.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

from netCDF4 import Dataset


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case')
    a = p.parse_args()
    evidence = Path('validation/evidence/reference-model')
    case = a.case
    rows = []

    def audit(label, script, args):
        name = case+'-original-audits-r2-'+label
        output = evidence/(name+'.json')
        assert not output.exists()
        command = [sys.executable, 'validation/reference_model/wilson_landis/'+script,
                   *args, '--name', name]
        completed = subprocess.run(command, check=True)
        result = json.loads(output.read_text())
        assert result['passed'] and result['case'] == case
        rows.append(dict(label=label, exit_code=completed.returncode, receipt=str(output)))
        return name, result

    damage, result = audit('common-damage', 'verify_saved_damage_kkt_blockwise.py',
        [case, '--old-case', case, '--old-state', '-2'])
    field = Path('build/reference-model/wilson-landis')/(case+'.e')
    with Dataset(field) as f:
        times = f['time_whole'][:]
        assert len(times) >= 2
        assert result['old_time'] == float(times[-2]) and result['time'] == float(times[-1])
    audit('damage-history', 'verify_saved_damage_history.py', [case])
    mass, _ = audit('mass', 'audit_direct_circular_precision_stricter_damage.py',
        [case, '--damage-gate', damage, '--mode', 'mass'])
    audit('admissibility', 'verify_circular_kgd_admissibility.py', [case])
    audit('work', 'audit_direct_circular_precision_stricter_damage.py',
        [case, '--damage-gate', damage, '--mode', 'work', '--mass', mass])
    audit('matrix-storage', 'diagnose_matrix_volume_storage.py', [case])
    output = evidence/(case+'-original-audits-r2-execution.json')
    assert not output.exists()
    paths = [Path(__file__), *[Path(row['receipt']) for row in rows]]
    summary = dict(scope=__doc__, case=case, passed=True, stages=rows,
        final_damage_old_state=-2, final_damage_old_time=result['old_time'],
        original_physical_gates_unchanged=True, full_KGD_agreement_verified=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths})
    output.write_text(json.dumps(summary, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
