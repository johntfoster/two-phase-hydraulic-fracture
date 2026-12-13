"""Check admissible moving-wall tests and reject fixed absolute fluid data."""
from pathlib import Path
import copy
import json
import numpy as np

from moving_boundary_tests import pin_lift, verify_fields
from essential_boundary_work import test_lift
from verify_intrinsic_pressure_input import read_parts
from verify_prepared_intrinsic_transfer import read
from verify_intrinsic_pressure_work_reader import sha


def main():
    E = Path('validation/evidence/reference-model')
    output = E / 'moving-boundary-admissible-tests-controls-r2.json'
    assert not output.exists()
    config_path = E / 'localwell-n48-moving-boundary-water-t1-r1-input-r1.json'
    config = json.loads(config_path.read_text())
    deck = Path(config['deck'])
    assert sha(deck) == config['deck_sha256']
    field = Path('build/reference-model/localwell-n48-traction-free-preparation-r1-prepare.e')
    f = read(field)
    X = f['points'][f['conn']]
    times = np.array([0., .1, .2])
    # Affine expansion respects the three pins while moving the other exterior DOFs.
    u = np.array([.01*t*t*X for t in times])
    vs = np.zeros_like(u)
    vs[1:] = np.diff(u,axis=0) / np.diff(times)[:,None,None,None]
    parts = read_parts(deck.read_text())
    parameters = config['parameters']
    positive = verify_fields(X,u,{'w':vs},times,parameters,parts)
    assert np.max(abs(pin_lift(X,vs[1]))) == 0
    assert np.isclose(np.max(abs(test_lift(X,vs[1]))), .006, rtol=0, atol=2e-17)
    # The two-phase helper must verify each phase independently.
    two = copy.deepcopy(parts)
    for axis in ['x','y']:
        two['BCs']['vg'+axis] = dict(two['BCs']['vw'+axis],variable='vg'+axis)
        two['Variables']['vg'+axis] = copy.deepcopy(two['Variables']['vw'+axis])
    both = verify_fields(X,u,{'g':vs,'w':vs},times,parameters,two)
    rejected=[]
    for label, velocities in [('zero absolute water velocity', {'w':np.zeros_like(vs)}),
                              ('displacement supplied as velocity', {'w':u}),
                              ('only gas violates relative boundary', {'g':np.zeros_like(vs),'w':vs})]:
        try:
            verify_fields(X,u,velocities,times,parameters,two if 'g' in velocities else parts)
        except AssertionError:
            rejected.append(label)
        else:
            raise AssertionError(label)
    paths=[Path(__file__),Path('validation/reference_model/moving_boundary_tests.py'),
           Path('validation/reference_model/batched_compliant_essential_work.py'),
           Path('validation/reference_model/essential_boundary_work.py'),config_path,deck,field]
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,single_phase=positive,
        two_phase=both,negative_controls_rejected=rejected,
        legitimate_exterior_motion_not_subtracted=True,three_pin_lift_exactly_zero_for_admissible_affine_motion=True,
        physical_fracture_or_work_balance_verified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output)


if __name__=='__main__':
    main()
