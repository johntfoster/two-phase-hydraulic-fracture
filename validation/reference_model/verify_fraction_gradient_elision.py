"""Compare disabled-gradient material values with its qualified default path.

This is a material dependency control. Coupled residual/Jacobian, native
checkpoint, phase mass and work equivalence require separate verification.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time


def remove_gradient_outputs(text, phases=('gas', 'water')):
    pattern = r'^  \[(?:'+ '|'.join(phases)+r')_gradient_\d\]\n(?:    [^\n]*\n)*?  \[\]\n'
    result, count = re.subn(pattern, '', text, flags=re.M)
    dim = 3 if '  dim = 3\n' in text else 2
    assert count == 3*dim*len(phases), count
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--app', required=True, type=Path)
    parser.add_argument('--default-material', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    receipt = evidence/(args.default_material+'.json')
    default = json.loads(receipt.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert default['passed']
    for path, digest in default['bindings'].items():
        assert sha(path) == digest, path
    app = args.app.resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == default['library_sha256']
    runtime = Path('.agent-runtime/reference-model')/args.name
    output = Path('build/reference-model')/args.name
    result_path = evidence/(args.name+'.json')
    assert not result_path.exists()
    runtime.mkdir(exist_ok=False)
    output.mkdir(exist_ok=False)
    env = dict(os.environ, LD_PRELOAD=str(library), OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    records, paths = [], [receipt, app, library, Path(__file__)]
    for record in default['records']:
        case = record['case']
        original = Path('.agent-runtime/reference-model')/args.default_material/(case+'.i')
        text = remove_gradient_outputs(original.read_text())
        marker = '    type = ADReferenceDamageEnergy\n'
        assert text.count(marker) == 1
        deck = runtime/(case+'.i')
        deck.write_text(text.replace(marker, marker+'    compute_fraction_gradients = false\n'))
        log = runtime/(case+'.log')
        base = output/case
        with log.open('x') as stream:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck),
                'Outputs/file_base='+str(base)], env=env, stdout=stream, stderr=subprocess.STDOUT)
            observed = None
            while child.poll() is None:
                if observed is None:
                    try:
                        proc = Path('/proc', str(child.pid))
                        libraries = {str(Path(line.split()[-1]).resolve()) for line in proc.joinpath('maps').read_text().splitlines()
                                     if 'libfour_phase_fracture-opt.so' in line}
                        if libraries:
                            observed = dict(pid=child.pid, libraries={p:sha(p) for p in libraries})
                    except FileNotFoundError:
                        pass
                time.sleep(.01)
        assert child.returncode == 0, (case, log)
        assert observed and observed['libraries'] == {str(library.resolve()):default['library_sha256']}
        old_csv = Path('build/reference-model')/args.default_material/(case+'.csv')
        old = list(csv.DictReader(old_csv.open()))[-1]
        new = list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
        differences = {k:abs(float(v)-float(old[k])) for k,v in new.items()}
        assert max(differences.values()) < 1e-13, (case, differences)
        records.append(dict(case=case, passed=True, maximum_absolute_difference=max(differences.values()),
                            observed_process=observed))
        paths += [original, deck, log, old_csv, base.with_suffix('.csv')]
        print(case, records[-1]['maximum_absolute_difference'], flush=True)
    rejections = []
    original = Path('.agent-runtime/reference-model')/args.default_material/'physical-nonuniform.i'
    for keep in ('gas', 'water'):
        text = remove_gradient_outputs(original.read_text(), phases=('water' if keep == 'gas' else 'gas',))
        text = text.replace('    type = ADReferenceDamageEnergy\n',
                            '    type = ADReferenceDamageEnergy\n    compute_fraction_gradients = false\n')
        deck = runtime/('reject-requested-'+keep+'-gradient.i')
        deck.write_text(text)
        log = deck.with_suffix('.log')
        with log.open('x') as stream:
            code = subprocess.run([str(app), '--n-threads=1', '-i', str(deck),
                'Outputs/file_base='+str(output/('reject-'+keep))], env=env,
                stdout=stream, stderr=subprocess.STDOUT).returncode
        rejected = code != 0 and 'A consumer requests a phase-fraction gradient' in log.read_text()
        assert rejected, (keep, code, log)
        rejections.append(dict(requested_phase=keep, exit_code=code, rejected=True))
        paths += [deck, log]
    paths += [app.parent/'src/materials/ADReferenceDamageEnergy.C',
              app.parent/'include/materials/ADReferenceDamageEnergy.h']
    result = dict(passed=True, scope=__doc__, records=records, requested_gradient_rejections=rejections,
        library_sha256=sha(library), default_material_receipt=str(receipt),
        coupled_flow_or_full_tangents_verified=False, performance_improvement_established=False,
        bindings={str(p):sha(p) for p in paths})
    with result_path.open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(result_path, flush=True)


if __name__ == '__main__':
    main()
