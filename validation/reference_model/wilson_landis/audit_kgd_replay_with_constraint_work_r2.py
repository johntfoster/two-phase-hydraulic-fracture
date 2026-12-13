"""Run the original six physical checks on an explicitly qualified known-step replay.

Preserve original short-run work results, including failures when nodes first
reach full damage. Damage, domain and storage checks are unchanged. The mass checker uses
symbolic continuous-pressure trace cancellation, matching the actual DG input.
The work check adds the independently reconstructed endpoint constraint term
at the original 2e-6 relative tolerance. This is an explicit audit extension;
it does not label the original six-check suite as passed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def checked(p):
    d = json.loads(Path(p).read_text())
    for source, digest in d.get('bindings', {}).items():
        assert sha(source) == digest, source
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(a.case+'-constraint-audits-r3-execution.json')
    assert not output.exists()
    root = Path(__file__).parent
    rows = []

    def stage(label, script, arguments, *, accept_raw_work_failure=False):
        name = a.case+('-replay-initial-source-'+label+'-r1' if label in ['mass', 'work'] else '-original-audits-r2-'+label)
        p = E/(name+'.json')
        if not p.exists():
            code = subprocess.run([sys.executable, str(root/script), *arguments,
                                   '--name', name]).returncode
            assert code == 0 or accept_raw_work_failure
        r = checked(p)
        assert r['case'] == a.case
        assert r['passed'] or accept_raw_work_failure
        if not accept_raw_work_failure:
            rows.append(dict(label=label, exit_code=0, receipt=str(p)))
        return name, r

    damage, gate = stage('common-damage', 'verify_saved_damage_kkt_blockwise.py',
        [a.case, '--old-case', a.case, '--old-state', '-2'])
    assert gate['old_state'] == -2
    history, _ = stage('damage-history', 'verify_saved_damage_history.py', [a.case])
    controls = checked(E/'KGD-enrichment-cancellation-controls-r1.json')
    assert controls['passed']
    mass, _ = stage('mass', 'audit_kgd_replay_enrichment_mass_r2.py',
        [a.case, '--damage-gate', damage])
    stage('admissibility', 'verify_circular_kgd_admissibility.py', [a.case])
    raw, raw_result = stage('work', 'audit_kgd_replay_precision_r2.py',
        [a.case, '--damage-gate', damage, '--mode', 'work', '--mass', mass],
        accept_raw_work_failure=True)
    name = a.case+'-stable-enrichment-constraint-work-r1'
    path = E/(name+'.json')
    if not path.exists():
        subprocess.run([sys.executable, str(root/'verify_kgd_constraint_work_r2.py'),
            a.case, '--work', raw, '--damage-history', history, '--name', name], check=True)
    work = checked(path)
    assert work['passed'] and work['case'] == a.case
    assert work['relative_work_gate'] == 2e-6 and work['all_noninitial_saved_states_audited']
    rows.append(dict(label='work', exit_code=0, receipt=str(path)))
    stage('matrix-storage', 'diagnose_kgd_replay_matrix_storage_r2.py', [a.case])
    paths = [E/'KGD-enrichment-cancellation-controls-r1.json', root/'audit_kgd_replay_enrichment_mass_r2.py', Path(__file__), root/'verify_kgd_constraint_work_r2.py', E/(raw+'.json'),
             *[Path(r['receipt']) for r in rows]]
    paths += [root/'kgd_replay_metadata_r2.py', E/(a.case+'-independent-field-assessment-r1.json')]
    result = dict(scope=__doc__, metadata_eligibility='known_accepted_step_replay with exact independent-DOF evidence', case=a.case, passed=True, stages=rows,
        original_physical_gates_unchanged=False,
        physical_tolerances_unchanged=True, damage_constraint_work_accounted=True,
        continuous_pressure_cancelled_symbolically_on_facets=True,
        original_short_run_work=str(E/(raw+'.json')),
        original_short_run_work_passed=raw_result['passed'],
        full_KGD_agreement_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
