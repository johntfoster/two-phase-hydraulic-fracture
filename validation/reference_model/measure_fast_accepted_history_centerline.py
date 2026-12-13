"""Use qualified cached Q2 arclength in the unchanged ridge/station reader.

Threshold topology, normal-ridge checks, station distances, original Gauss
orders and root tolerances are retained. The completed-history comparison
covers every saved state before new snapshot stations are adopted.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import sys
import time
import types

from accepted_history_snapshot import require_closed_history_data
import fast_q2_centerline_r2 as fast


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
    assert run['all_ranks_library_verified']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    domain_path = E/(args.domain_gate+'.json')
    controls = [E/(stem+'.json') for stem in ['crack-centerline-controls-r1', 'fast-Q2-centerline-arclength-controls-r2']]
    manifest = Path('.agent-runtime/accepted-history-centerline-reader-r1/reader-manifest.json').resolve()
    for path in [domain_path, manifest, *controls]:
        record = json.loads(path.read_text())
        if path != manifest:
            assert record['passed']
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    assert json.loads(domain_path.read_text())['case'] == args.case
    reader = manifest.parent/'measure_crack_centerline.py'
    spec = importlib.util.spec_from_file_location('cached_Q2_accepted_centerline', reader)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.arclength = fast.arclength
    original = module.behind_right_tip
    module.behind_right_tip = types.FunctionType(original.__code__,
        dict(original.__globals__, arclength=fast.arclength), argdefs=original.__defaults__)
    sys.argv = [str(reader), args.case, '--name', args.name]
    start = time.perf_counter()
    module.main()
    elapsed = time.perf_counter()-start
    result = json.loads(output.read_text())
    paths = [Path(__file__), run_path, domain_path, manifest, reader, Path(fast.__file__),
             Path(__file__).with_name('fast_q2_centerline.py'), *controls]
    comparison = None
    if args.reference_centerline:
        reference_path = E/(args.reference_centerline+'.json')
        reference = json.loads(reference_path.read_text())
        for p, h in reference['bindings'].items():
            assert sha(p) == h, p
        old_field = Path('build/reference-model')/(reference['case']+'.e')
        new_field = Path('build/reference-model')/(args.case+'.e')
        assert sha(old_field) == sha(new_field)
        maximum, number = 0., 0

        def compare(a, b):
            nonlocal maximum, number
            assert type(a) is type(b)
            if isinstance(a, dict):
                assert a.keys() == b.keys()
                for key in a:
                    compare(a[key], b[key])
            elif isinstance(a, list):
                assert len(a) == len(b)
                for x, y in zip(a, b):
                    compare(x, y)
            elif isinstance(a, float):
                maximum = max(maximum, abs(a-b))
                number += 1
                assert abs(a-b) < 2e-12, (a, b)
            else:
                assert a == b

        compare(reference['records'], result['records'])
        comparison = dict(passed=True, compared_states=len(result['records']),
            scalar_entries=number, maximum_absolute_difference=maximum,
            absolute_comparison_gate=2e-12, topology_and_availability_identical=True)
        paths.extend([reference_path, old_field])
    result.update(cached_Q2_centerline_scope=__doc__, elapsed_seconds=elapsed,
        completed_reference_comparison=comparison, accepted_history_snapshot=True,
        source_run_completion_verified=False, snapshot_restart_qualified=False,
        full_physics_acceptance_verified=False, physical_opening_resolution_verified=False)
    result['bindings'].update({str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'elapsed', elapsed, 'comparison', comparison, flush=True)


if __name__ == '__main__':
    main()
