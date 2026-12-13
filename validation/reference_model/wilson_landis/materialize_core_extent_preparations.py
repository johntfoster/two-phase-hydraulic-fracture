"""Give geometry-qualified mesh candidates separate mechanical-run identities."""
from pathlib import Path
import hashlib
import json
import shutil


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    checker = evidence/'KGD-target25-core40-MOOSE-input-check-r1.json'
    checks = json.loads(checker.read_text())
    assert checks['passed'] and not checks['mechanical_or_hydraulic_advances_solved']
    for path, digest in checks['bindings'].items():
        assert sha(path) == digest, path
    for spacing in ['0p5', '0p2']:
        source = evidence/f'KGD-target25-core40-h{spacing}-geometry-plan-r1-input.json'
        plan = json.loads(source.read_text())
        for path, digest in plan['bindings'].items():
            assert sha(path) == digest, path
        case = f'KGD-target25-core40-h{spacing}-preparation-r1'
        runtime = Path('.agent-runtime/reference-model/wilson-landis')/case
        runtime.mkdir(exist_ok=False)
        original = Path(plan['deck'])
        deck = runtime/'prepare.i'
        shutil.copyfile(original, deck)
        assert sha(original) == sha(deck)
        parameters = dict(plan['parameters'], name=case)
        control = runtime/'input-control.json'
        control.write_text(json.dumps(dict(scope=__doc__, parameters=parameters,
            input_sha256=sha(deck), source_geometry_plan=str(source)), indent=2)+'\n')
        record = dict(plan, parameters=parameters, deck=str(deck),
            source_geometry_plan=str(source), mechanical_application_executed=False,
            MOOSE_checked_input_bytes_retained=True,
            bindings=dict(plan['bindings'], **{str(path):sha(path)
                for path in [Path(__file__), checker, source, deck, control]}))
        output = evidence/(case+'-input.json')
        assert not output.exists()
        output.write_text(json.dumps(record, indent=2)+'\n')
        print(output)


if __name__ == '__main__':
    main()
