"""Compare the production energy header with independent 90-digit derivatives."""
from pathlib import Path
import csv
import hashlib
import io
import json
import subprocess

import mpmath as mp


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    folder = Path('.agent-runtime/stable-spectral-energy-reproduction')
    folder.mkdir(exist_ok=False)
    source = Path('validation/reference_model/spectral_energy_probe.C')
    header = Path('moose_app/include/utils/ReferenceDamageConstitutive.h')
    binary = folder/'probe'
    command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh',
        'run', '--', 'mpicxx', '-std=c++17', '-O2', '-I', str(header.parent),
        str(source), '-o', str(binary)]
    with (folder/'build.log').open('w') as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    output = subprocess.check_output([str(binary)], text=True)
    (folder/'values.csv').write_text(output)
    mp.mp.dps = 90
    G, K, shape, damage = map(mp.mpf, ['.375', '.625', '1.01', '.65'])
    lam = K - 2*G/3
    degradation = shape*(1-mp.exp(mp.log((shape-1)/shape)*(1-damage)**2))

    def energy(x, y):
        trace = x+y
        plus = lam*max(trace, 0)**2/2 + G*(max(x, 0)**2+max(y, 0)**2)
        minus = lam*min(trace, 0)**2/2 + G*(min(x, 0)**2+min(y, 0)**2)
        drained = G/2*sum(mp.expm1(2*(z-trace/3))-2*(z-trace/3)
                          for z in [x, y, mp.mpf(0)]) + K*trace**2/2
        return drained*(degradation*plus+minus)/(plus+minus)

    records = []
    for row in csv.reader(io.StringIO(output)):
        ratio, scale, *computed = map(float, row)
        x, y = mp.mpf(scale), mp.mpf(ratio)*mp.mpf(scale)
        reference = [energy(x, y), mp.diff(lambda t: energy(t, y), x),
            mp.diff(lambda t: energy(x, t), y), mp.diff(lambda t: energy(t, y), x, 2),
            mp.diff(energy, (x, y), (1, 1)), mp.diff(lambda t: energy(x, t), y, 2)]
        errors = [float(abs(mp.mpf(a)-b)) for a, b in zip(computed, reference)]
        records.append(dict(ratio=ratio, scale=scale,
            energy_relative_error=errors[0]/float(abs(reference[0])),
            gradient_absolute_error=max(errors[1:3]), hessian_absolute_error=max(errors[3:])))
    assert len(records) == 36
    assert max(r['hessian_absolute_error'] for r in records) < 5e-12
    assert max(r['energy_relative_error'] for r in records) < 5e-12
    target = Path('validation/evidence/reference-model/stable-spectral-energy-reproduction.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Principal-coordinate fixed-sign energy and '
        'derivatives, including the existing numerical tiny-strain limit; not a global '
        'finite-element tangent or a check across sign switches', precision_digits=90,
        passed=True, cases=records, compile_command=command,
        sha256={str(p): digest(p) for p in [source, header, Path(__file__), binary,
            folder/'build.log', folder/'values.csv']}), indent=2)+'\n')
    print(target)


if __name__ == '__main__':
    main()
