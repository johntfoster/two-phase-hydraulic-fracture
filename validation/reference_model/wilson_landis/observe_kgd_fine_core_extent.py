"""Compare qualified fine compact-core prefixes with the recovered broad core.

Each source must retain all six physical audits, its independently prepared
initial state and its complete accepted time prefix. This records differences;
it does not promote the compact mesh or establish spatial/time convergence.
The compact core is a target25 cost control only.
"""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import time
import traceback

import numpy as np
from netCDF4 import Dataset

from verify_kgd_bracket_prefix import checked, sha, compare_prefix


def live(handle):
    proc = Path('/proc', str(handle['pid']))
    try:
        stat = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
        return (int(stat[19]) == handle['birth_ticks'] and stat[0] not in ('Z', 'X')
                and handle['script'].encode() in (proc / 'cmdline').read_bytes())
    except FileNotFoundError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--check-ready', action='store_true')
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    D = Path('.agent-runtime/detached-launches')
    B = Path('build/reference-model/wilson-landis')
    owner_path = D / 'KGD-fine-core40-matched-prefix-r2-launch.json'
    owner = json.loads(owner_path.read_text())
    assert sha(owner['script']) == owner['script_sha256']
    cases = [f'KGD-fine-core40-matched-step{n:02d}-r2'
             for n in (5, 6, 7, 8)]
    baseline = 'KGD-fine-controller-accepted-prefix-closure-r1'
    baseline_summary = baseline + '-constraint-audits-r3-execution'
    baseline_transfer = 'KGD-fine-controller-closure-core-extent-initial-r1'
    assert checked(E / (baseline_summary + '.json'))['passed']
    assert checked(E / (baseline_transfer + '.json'))['passed']
    controls = E / 'KGD-common-prefix-reader-controls-r1.json'
    assert checked(controls)['passed']
    helpers = [Path(__file__).with_name(n) for n in ('compare_kgd_common_prefix_region.py','verify_prepared_kgd_transfer.py','verify_kgd_bracket_prefix.py','circular_kgd_fields.py','common_core_quadrature.py')]
    frozen_helpers = {str(p):sha(p) for p in helpers}
    if a.check_ready:
        print(json.dumps(dict(producer_verified_live=live(owner),
              ready=[c for c in cases if
                     (E / (c + '-constraint-audits-r3-execution.json')).exists()],
              existing_baseline_and_reader_controls_verified=True)))
        return
    state = D / (a.name + '-state.json')
    output = E / (a.name + '-execution.json')
    assert not state.exists() and not output.exists()
    record = dict(scope=__doc__, passed=False, completed={}, stages=[],
                  stage='waiting_for_completed_physical_audits',
                  no_additional_solver=True, candidate_mesh_promoted=False,
                  full_KGD_agreement_verified=False,
                  physical_opening_resolution_verified=False, frozen_helpers=frozen_helpers)
    paths = [Path(__file__), owner_path, Path(owner['script']), controls,
             E / (baseline_summary + '.json'), E / (baseline_transfer + '.json'), *helpers]

    def save():
        record['observed_unix'] = time.time()
        temporary = state.with_suffix('.tmp')
        temporary.write_text(json.dumps(record, indent=2) + '\n')
        temporary.replace(state)

    def run(label, command, receipt):
        assert not receipt.exists()
        record['stage'] = label
        save()
        with (D / (a.name + '-' + label + '.log')).open('x') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
            code = child.wait()
        record['stages'].append(dict(label=label, exit_code=code, receipt=str(receipt)))
        save()
        assert code == 0
        result = checked(receipt)
        assert result.get('passed', result.get('diagnostic_completed', False))
        paths.append(receipt)
        return result

    save()
    try:
        os.sched_setaffinity(0, {13})
        os.nice(15)
        while True:
            assert sha(owner['script']) == owner['script_sha256']
            for path,digest in frozen_helpers.items():
                assert sha(path) == digest
            for case in cases:
                if case in record['completed']:
                    continue
                summary = E / (case + '-constraint-audits-r3-execution.json')
                if not summary.exists():
                    continue
                assert checked(summary)['passed']
                source = checked(E / (case + '.json'))
                assert source['exit_code'] == 0 and source['all_ranks_library_verified']
                assert source['library_sha256'] == checked(E/(baseline+'.json'))['library_sha256']
                predecessor = source['parameters']['native_recovery_from']
                prefix = compare_prefix(B / (predecessor + '.e'), B / (case + '.e'))
                transfer = case + '-fine-core-extent-initial-r1'
                transfer_path = E / (transfer + '.json')
                if not transfer_path.exists():
                    run(case + '-initial', [sys.executable,
                        'validation/reference_model/wilson_landis/verify_prepared_kgd_transfer.py',
                        case, '--name', transfer], transfer_path)
                assert checked(transfer_path)['passed']
                with Dataset(B / (case + '.e')) as field:
                    times = np.asarray(field['time_whole'][:]) / source['parameters']['time_scale']
                name = case + '-fine-core120-vs40-all-saved-stages-r1'
                comparison = E / (name + '.json')
                result = run(case + '-comparison', [sys.executable,
                    'validation/reference_model/wilson_landis/compare_kgd_common_prefix_region.py',
                    '--coarse-summary', baseline_summary,
                    '--fine-summary', case + '-constraint-audits-r3-execution',
                    '--coarse-initial-transfer', baseline_transfer,
                    '--fine-initial-transfer', transfer,
                    '--comparison-core-width', '40', '--same-spacing-extent-control',
                    '--times', *[repr(float(t)) for t in times], '--name', name], comparison)
                record['completed'][case] = dict(comparison=str(comparison),
                    complete_inherited_prefix=prefix, every_saved_stage_compared=True,
                    normalized_end_time=float(times[-1]),
                    endpoint_metrics=result['records'][-1]['metrics'],
                    bindings={str(p): sha(p) for p in [summary, transfer_path, comparison]})
                paths += [summary, transfer_path]
                save()
            if len(record['completed']) == len(cases):
                record.update(passed=True, stage='all_completed_segments_compared')
                break
            record['producer_verified_live'] = live(owner)
            if not record['producer_verified_live']:
                record['stage'] = 'producer_terminal_with_uncompared_segments'
                break
            record['stage'] = 'waiting_for_completed_physical_audits'
            save()
            time.sleep(30)
    except Exception as error:
        record.update(stage='stopped_for_inspection', error=repr(error),
                      traceback=traceback.format_exc())
    finally:
        save()
        record['bindings'] = {str(p): sha(p) for p in paths}
        output.write_text(json.dumps(record, indent=2) + '\n')


if __name__ == '__main__':
    main()
