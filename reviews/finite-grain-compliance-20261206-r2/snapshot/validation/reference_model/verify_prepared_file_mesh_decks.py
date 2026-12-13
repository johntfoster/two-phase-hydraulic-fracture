"""Check the sole fixed-seed IC addition and wrong-mesh preparation rejection.

Captures generated inputs without executing MOOSE. Coupled file-mesh runs
must still pass separate preparation, field transfer and equation audits.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import prepared_intrinsic_fracture as driver


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    assert not output.exists()
    paths = [Path(__file__),Path(driver.__file__),Path(driver.__file__).with_name('fracture_injection.py'),
             Path(driver.__file__).with_name('input_file.py')]
    original_run = driver.run; original_argv = sys.argv; captured = []

    def capture(*values):
        captured.append(values)

    records = []
    try:
        driver.run = capture
        for phase in ['water','capillary']:
            case = args.name+'-'+phase
            prepare = ('one-solid-prepared-intrinsic-water-six-step-r1-prepare' if phase == 'water'
                       else 'one-solid-prepared-intrinsic-capillary-six-step-r3-prepare')
            sys.argv = ['prepared_intrinsic_fracture.py','--name',case,'--prepared-from',prepare]
            if phase == 'capillary':
                sys.argv += ['--gas','.1','--capillary-curvature','.2','--quadrature-order','SEVENTH']
            before = len(captured); driver.main(); assert len(captured) == before+1
            path = Path('.agent-runtime/reference-model')/case/'flow.i'
            oldcase = f'one-solid-prepared-intrinsic-{phase}-exact-BC-six-step-r1'
            old = Path('.agent-runtime/reference-model')/oldcase/'flow.i'
            addition = "  [d_starter]\n    type = ConstantIC\n    variable = d\n    boundary = starter\n    value = 1\n  []\n"
            assert path.read_text().count(addition) == 1
            assert path.read_text().replace(addition, '') == old.read_text()
            assert not (Path('build/reference-model')/(case+'.e')).exists()
            records.append(dict(case=phase,default_flow_input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                byte_identical_after_removing_only_exact_seed_IC_to=oldcase))
            paths += [path,old,E/(prepare+'.json')]
        mesh = Path('build/reference-model/transverse-graded-geometry-source-controls-r1/normal84.msh')
        sys.argv = ['prepared_intrinsic_fracture.py','--name',args.name+'-wrong-preparation',
                    '--mesh-file',str(mesh),'--prepared-from','one-solid-prepared-intrinsic-water-six-step-r1-prepare']
        before = len(captured)
        try:
            driver.main()
        except AssertionError as error:
            assert 'Preparation input physics/mesh must match exactly.' in str(error)
            rejected = str(error)
        else:
            raise AssertionError('Wrong-mesh preparation was accepted.')
        assert len(captured) == before
        paths.append(mesh)
    finally:
        driver.run = original_run; sys.argv = original_argv
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,
        wrong_mesh_preparation_rejected=rejected,application_executions=0,
        coupled_file_mesh_verification_established=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
