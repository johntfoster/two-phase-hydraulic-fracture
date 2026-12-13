"""Reproduce the late Hessian request and verify early FE data registration."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shlex
import subprocess


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model')/args.name
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not evidence.exists()
    runtime.mkdir(parents=True)
    source = Path(__file__).with_name('lower_dimension_hessian_probe.C')
    config = Path(os.environ['CONDA_PREFIX'])/'libmesh/bin/libmesh-config'
    def flags(*opts):
        return shlex.split(subprocess.check_output([str(config), *opts], text=True))
    binary = runtime/'probe'
    command = flags('--cxx')+flags('--cppflags', '--cxxflags', '--include')
    command += [str(source), '-o', str(binary)]+flags('--ldflags', '--libs')
    build_log = runtime/'build.log'
    with build_log.open('w') as out:
        subprocess.run(command, check=True, stdout=out, stderr=subprocess.STDOUT)
    cases = []
    for mode in ['early', 'late']:
        log = runtime/(mode+'.log')
        with log.open('w') as out:
            run = subprocess.run([str(binary), mode], stdout=out, stderr=subprocess.STDOUT)
        text = log.read_text()
        if mode == 'early':
            assert run.returncode == 0 and text.count('after second mapping') == 2
        else:
            assert run.returncode != 0 and 'after first mapping' in text
            assert 'before second mapping' in text and 'after second mapping' not in text
        cases.append(dict(mode=mode, exit_code=run.returncode, log=str(log), log_sha256=sha(log)))
    paths = [Path(__file__), source, build_log, binary]
    evidence.write_text(json.dumps(dict(scope='Library FE data-registration diagnostic for quadratic one-dimensional elements embedded in two dimensions. Early requests pass straight and curved cases; deliberate late request is rejected. No physical model, conservation or hydraulic-figure claim.',
        command=command, cases=cases, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(evidence, flush=True)


if __name__ == '__main__':
    main()
