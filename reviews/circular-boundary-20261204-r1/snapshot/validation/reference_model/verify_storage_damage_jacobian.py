"""Check transient storage derivatives including damage and both enriched fields."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--evidence-name', default='stable-storage-damage-jacobian')
    parser.add_argument('--pressure-ramp', type=float, default=0.)
    args = parser.parse_args()
    original = Path('.agent-runtime/reference-model/volume-jacobian.i')
    original_proof = Path('validation/evidence/reference-model/volume-jacobian.json')
    assert json.loads(original_proof.read_text())['input_sha256'] == digest(original)
    folder = Path('.agent-runtime')/args.evidence_name
    folder.mkdir(exist_ok=False)
    text = original.read_text()
    if args.pressure_ramp:
        text = text.replace('[Functions]\n', '[Functions]\n  [pressure_ramp]\n'
            '    type = ParsedFunction\n'+f"    expression = '.31+({args.pressure_ramp:.17g})*t'\n  []\n")
        old = '    type = DirichletBC\n    variable = pw\n    value = 0.3'
        assert text.count(old) == 1
        text = text.replace(old, '    type = FunctionDirichletBC\n    variable = pw\n'
            '    function = pressure_ramp')
    for phase in ['gas', 'water']:
        text = text.replace('local = fracture_'+phase+'_reference_mass',
                            'local = fracture_'+phase+'_mass_rate')
    text = text.replace('  type = Steady',
        '  type = Transient\n  scheme = implicit-euler\n  dt = .1\n  dtmin = .1\n  end_time = .1')
    text = text.replace('  nl_max_its = 8', '  nl_max_its = 1')
    path, log = folder/'probe.i', folder/'probe.log'
    path.write_text(text)
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    with log.open('w') as output:
        child = subprocess.run([str(app), '--n-threads=1', '-i', str(path)],
            stdout=output, stderr=subprocess.STDOUT,
            env=dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
    errors = [float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log.read_text())]
    assert errors and max(errors) < 2e-6, (child.returncode, errors, log)
    assert digest(library) == before
    target = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='First transient Newton matrix of a constitutive '
        'fixture with both phase storage rates and active displacement, damage, continuous '
        'pressure/saturation and cell enrichments. One-iteration/minimum-step limit deliberately '
        'prevents a physical-convergence interpretation; local source constraints are artificial.',
        relative_Frobenius_defects=errors, execution_exit_code=child.returncode,
        prescribed_pressure_ramp=args.pressure_ramp,
        library_sha256=before, sha256={str(p): digest(p) for p in [original, original_proof,
            path, log, Path(__file__), Path('moose_app/src/materials/ADReferenceDamageEnergy.C')]}), indent=2)+'\n')
    print('Storage/damage Jacobian:', errors)


if __name__ == '__main__':
    main()
