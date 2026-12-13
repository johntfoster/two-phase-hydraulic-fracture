"""Apply the existing current-arclength diagnostic to immutable snapshots.

Only the completed-execution guard changes in a frozen reader copy. Ridge
checks, topology, Q2 geometry, quadrature and own-tip stations are unchanged.
The snapshot never acquires a successful application exit status.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import sys

from accepted_history_snapshot import require_closed_history_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--domain-gate', required=True)
    parser.add_argument('--reference-centerline')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    run_path = E/(args.case+'.json')
    run = json.loads(run_path.read_text())
    assert run['accepted_history_snapshot'] and require_closed_history_data(run)
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    domain_path = E/(args.domain_gate+'.json')
    controls_path = E/'crack-centerline-controls-r1.json'
    for path in [domain_path, controls_path]:
        record = json.loads(path.read_text())
        assert record['passed']
        for p, digest in record['bindings'].items():
            assert sha(p) == digest, p
    assert json.loads(domain_path.read_text())['case'] == args.case
    source = Path(__file__).resolve().parent
    original = source/'measure_crack_centerline.py'
    target = Path('.agent-runtime/accepted-history-centerline-reader-r1').resolve()
    manifest = target/'reader-manifest.json'
    if not manifest.exists():
        target.mkdir(exist_ok=False)
        for name in ['crack_centerline.py', 'accepted_history_snapshot.py', 'transverse_mesh.py', 'wilson_landis']:
            (target/name).symlink_to(source/name, target_is_directory=(source/name).is_dir())
        text = original.read_text()
        before = "run=json.loads(receipt.read_text());assert run['exit_code']==0"
        after = "run=json.loads(receipt.read_text());assert require_closed_history_data(run)"
        assert text.count(before) == 1 and text.count('from pathlib import Path') == 1
        text = text.replace(before, after).replace('from pathlib import Path',
            'from accepted_history_snapshot import require_closed_history_data\nfrom pathlib import Path')
        adapted = target/original.name
        compile(text, str(adapted), 'exec')
        adapted.write_text(text)
        paths = [Path(__file__), original, adapted, source/'accepted_history_snapshot.py']
        manifest.write_text(json.dumps(dict(physical_math_changed=False,
            guard_replacement=[before, after], bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    data = json.loads(manifest.read_text())
    for p, digest in data['bindings'].items():
        assert sha(p) == digest, p
    spec = importlib.util.spec_from_file_location('accepted_history_centerline_reader', target/original.name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.argv = [str(target/original.name), args.case, '--name', args.name]
    module.main()
    result = json.loads(output.read_text())
    paths = [Path(__file__), manifest, original, run_path, domain_path, controls_path]
    exact = False
    if args.reference_centerline:
        reference_path = E/(args.reference_centerline+'.json')
        reference = json.loads(reference_path.read_text())
        for p, digest in reference['bindings'].items():
            assert sha(p) == digest, p
        assert reference['records'] == result['records'], 'Completed-case current-arclength reader differs.'
        paths.append(reference_path)
        exact = True
    result.update(accepted_history_scope=__doc__, accepted_history_snapshot=True,
                  source_run_completion_verified=False, snapshot_restart_qualified=False,
                  full_physics_acceptance_verified=False,
                  completed_reference_records_exactly_reproduced=exact)
    result['bindings'].update({str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'exact completed reference:', exact, flush=True)


if __name__ == '__main__':
    main()
