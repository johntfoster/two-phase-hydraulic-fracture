"""Verify numerical rank consensus separately from root-only trigger messages.

Preserve the original complete-record comparison failure. This check reads
its bound logs without replaying the application. It qualifies the numerical
reporting only; selected directional errors do not certify the full Jacobian.
"""
from pathlib import Path
import argparse
import hashlib
import json

from recover_late_jacobian_log import recover


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    source = E/(args.case+'.json'); run = json.loads(source.read_text())
    output = E/(args.name+'.json'); assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert run['diagnostic_completed'] and run['all_ranks_library_verified']
    assert run['all_requested_actions_reported'] and run['complete_row_reports']
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    folder = Path('.agent-runtime/reference-model/wilson-landis')/args.case/'rank-logs'
    logs = [folder/f'rank{i}.log' for i in range(4)]
    records = [recover(path.read_text()) for path in logs]
    trigger = run['requested_jacobian_call']
    assert records[0]['trigger_calls'] == [trigger]
    assert all(record['trigger_calls'] == [] for record in records[1:])
    for key in ['actions', 'row_blocks', 'missing_row_blocks', 'completion_marker_present']:
        assert all(record[key] == records[0][key] for record in records[1:]), key
    assert records[0]['completion_marker_present'] and not records[0]['missing_row_blocks']
    summary = []
    for variable in run['variables']:
        rows = [row for row in records[0]['actions'] if row['variable'] == variable]
        best = min(rows, key=lambda row: row['relative_error'])
        summary.append(dict(variable=variable, best_global_directional_error=best,
                            full_column_certified=False))
    paths = [Path(__file__), Path(__file__).with_name('recover_late_jacobian_log.py'), source]+logs
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, case=args.case,
        numerical_rank_reports_identical=True, root_only_trigger_calls=[trigger],
        original_complete_record_comparison=run['rank_reports_identical'],
        original_failed_driver_report_preserved=True, global_action_count=len(records[0]['actions']),
        row_block_count=len(records[0]['row_blocks']), direction_summary=summary,
        full_jacobian_certified=False, physical_trajectory_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(output, summary, flush=True)


if __name__ == '__main__':
    main()
