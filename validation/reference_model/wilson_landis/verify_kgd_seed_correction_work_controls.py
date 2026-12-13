"""Independent signed-work and rejection controls for initial seed correction."""
from pathlib import Path
import json
import numpy as np
from kgd_seed_correction_work import seed_correction_power
from compare_joint_startup_scales import sha


def main():
    eps=np.finfo(float).eps
    options=dict(first_step=True,explicit_unit_seed_bound=True,bound_tolerance=32*eps)
    records=[]
    # Exactly represented data make omitted and wrong-sign work visibly fail.
    for force in [2.**53,-2.**53]:
        r=seed_correction_power(np.array([1.]),np.array([1.+eps]),np.array([force]),1.,**options)
        expected=-force*eps
        assert r['fixed_seed_test_power']==expected
        cone=.75
        source_minus_internal=cone-expected
        corrected=source_minus_internal-cone+r['fixed_seed_test_power']
        omitted=source_minus_internal-cone
        wrong_sign=source_minus_internal-cone-r['fixed_seed_test_power']
        assert corrected==0 and abs(omitted)>2e-6 and abs(wrong_sign)>2e-6
        records.append(dict(residual=force,known_seed_power=expected,correct_defect=corrected,
            omitted_seed_defect=omitted,wrong_sign_defect=wrong_sign))
    negative={}
    for label,current,previous,kwargs in [
        ('nonunit_final',1.+eps,1.+eps,{}),
        ('noninitial_correction',1.,1.+eps,dict(first_step=False)),
        ('unqualified_bound',1.,1.+eps,dict(explicit_unit_seed_bound=False)),
        ('larger_initial_error',1.,1.+64*eps,{}),
        ('initial_undershoot',1.,1.-eps,{}),
        ('altered_bound_tolerance',1.,1.+eps,dict(bound_tolerance=64*eps))]:
        try:seed_correction_power(np.array([current]),np.array([previous]),np.array([1.]),1.,**(options|kwargs))
        except AssertionError:negative[label]=True
        else:raise AssertionError(label)
    zero=seed_correction_power(np.array([1.]),np.array([1.]),np.array([2.]),1.,
        first_step=False,explicit_unit_seed_bound=False,bound_tolerance=32*eps)
    assert zero['fixed_seed_test_power']==0 and not zero['initial_seed_roundoff_correction_accounted']
    paths=[Path(__file__),Path(__file__).with_name('kgd_seed_correction_work.py'),
        Path(__file__).with_name('verify_kgd_constraint_work_r2.py')]
    out=Path('validation/evidence/reference-model/KGD-seed-correction-work-controls-r1.json');assert not out.exists()
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,signed_work_controls=records,
        rejected_mutations=negative,exact_constant_seed_control=zero,relative_work_gate=2e-6,
        full_KGD_agreement_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out)

if __name__=='__main__':main()
