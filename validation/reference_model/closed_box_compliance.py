"""Explicit-compliance replay of the parent-EG capillary compression box.

Retain the original coupled equations, quadrature, loads and verification
gates. Add only the grain-compliance input and its independent scalar energy.
Observe the actual serial application mapping rather than infer it from the
requested executable or the preload setting.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

import closed_box as original
from damaged_grain_reference import evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument('--name',required=True)
    parser.add_argument('--grain-compliance',choices=['zero','physical'],required=True)
    args,remaining = parser.parse_known_args()
    assert '--app' not in remaining
    app = Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    lib = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    expected = 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    assert sha(lib) == expected
    beta = 1/original.reference_data().Ks[0] if args.grain_compliance=='physical' else 0.
    old_make = original.make

    def make(path,*values):
        old_make(path,*values)
        text = path.read_text()
        marker = '    type = ADReferenceDamageEnergy\n'
        assert text.count(marker)==1 and 'beta_s =' not in text
        path.write_text(text.replace(marker,marker+f'    beta_s = {beta:.17g}\n'))

    observed = []
    def run(command,*,env,stdout,stderr):
        assert Path(command[0]).resolve()==app
        child = subprocess.Popen(command,env=env,stdout=stdout,stderr=stderr)
        birth = None
        while child.poll() is None:
            try:
                proc = Path('/proc',str(child.pid))
                stat = proc.joinpath('stat').read_text().rsplit(')',1)[1].split()
                if birth is None: birth = int(stat[19])
                assert birth==int(stat[19])
                paths = {line.split()[-1] for line in proc.joinpath('maps').read_text().splitlines()
                         if 'libfour_phase_fracture-opt.so.' in line}
                if paths and not observed:
                    libraries = {path:sha(path) for path in paths}
                    assert set(libraries.values())=={expected}
                    observed.append(dict(pid=child.pid,birth_ticks=birth,libraries=libraries,
                                         affinity=sorted(os.sched_getaffinity(child.pid))))
            except (FileNotFoundError,ProcessLookupError):
                pass
            time.sleep(.02)
        return subprocess.CompletedProcess(command,child.returncode)

    original.make = make
    original.evaluate = lambda F,d,q,pw,S,data: evaluate(F,d,q,pw,S,data,beta)
    original.subprocess.run = run
    sys.argv = [sys.argv[0],'--name',args.name,'--app',str(app),'--fracture-problem',*remaining]
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    try:
        original.main()
    except Exception as error:
        failure = out.with_name(out.stem+'-execution-failure.json')
        assert not failure.exists()
        failure.write_text(json.dumps(dict(scope=__doc__,passed=False,error=repr(error),
                                          beta_s=beta,grain_compliance_choice=args.grain_compliance,
                                          observed_application_processes=observed,
                                          entrypoint_sha256=sha(__file__)),indent=2)+'\n')
        raise
    assert len(observed)==1 and sha(lib)==expected
    result = json.loads(out.read_text())
    paths = [Path(__file__),Path(__file__).with_name('damaged_grain_reference.py')]
    result.update(passed=True,compliance_replay_scope=__doc__,beta_s=float(beta),
                  grain_compliance_choice=args.grain_compliance,
                  all_mapped_application_libraries_verified=True,
                  observed_application_processes=observed,pressure_saturation_discretization='centered conservative EG with accepted-state entropy viscosity',
                  physical_crack_propagation_verified=False)
    result['bindings'].update({str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
