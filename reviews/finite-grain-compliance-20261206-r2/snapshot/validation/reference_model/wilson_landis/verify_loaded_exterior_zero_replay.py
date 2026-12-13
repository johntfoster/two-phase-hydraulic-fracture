"""Zero exterior loading preserves the complete moving EG coupled solution."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from compare_circular_moving_controls import moving_fields


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    old='circular-moving-gas-water-n2-r1';new='circular-moving-gas-water-loadedlib-zero-r1'
    paths=[E/(n+'.json') for n in [old,new,'circular-moving-gas-water-loadedlib-zero-work-r1','circular-moving-gas-water-loadedlib-zero-balance-r1']]
    for path in paths:
        d=json.loads(path.read_text());assert all(sha(f)==h for f,h in d['bindings'].items())
        if 'exit_code' in d:assert d['exit_code']==0
        if 'passed' in d:assert d['passed']
    f0,t0=moving_fields(old);f1,t1=moving_fields(new)
    assert f0.keys()==f1.keys() and np.max(abs(t0-t1))<1e-12
    errors={str(k):float(np.max(abs(f0[k]-f1[k]))/max(1.,np.max(abs(f0[k])))) for k in f0}
    maximum=max(errors.values());assert maximum<2e-9,maximum
    paths += [Path(__file__),Path(__file__).with_name('compare_circular_moving_controls.py'),Path(__file__).with_name('compare_circular_two_fluid.py')]
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,maximum_scaled_field_defect=maximum,compared_fields=len(errors),
        includes='All saved Q2 displacement/velocities, true CG1/P0 pressure/saturation, entropy diagnostics, cell phase masses, reactions and exterior modes.',
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out,maximum)


if __name__=='__main__':main()
