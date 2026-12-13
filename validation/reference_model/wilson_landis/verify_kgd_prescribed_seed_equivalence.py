"""Positive and mutation controls for the narrow prescribed-seed comparison."""
from pathlib import Path
import json
from kgd_prescribed_seed_equivalence import BASE, EXTRA, SEED_BC, canonical_bounds, compare_equation_sections
from compare_joint_startup_scales import sha


def main():
    out=Path('validation/evidence/reference-model/KGD-prescribed-seed-input-equivalence-controls-r1.json')
    assert not out.exists()
    paths=[Path(__file__),Path(__file__).with_name('kgd_prescribed_seed_equivalence.py'),
        Path(__file__).with_name('compare_kgd_spatial_stages_r2.py')]
    original=Path('.agent-runtime/reference-model/wilson-landis/KGD-h0p2-monitored-large-start-r1/flow.i')
    prescribed=Path('.agent-runtime/reference-model/wilson-landis/KGD-h0p2-prescribed-seed-start-r1/flow.i')
    paths += [original,prescribed]
    a,b=original.read_text(),prescribed.read_text()
    names=['Kernels','DGKernels','ScalarKernels','BCs','Bounds','Materials','Variables']
    evidence=compare_equation_sections(a,b,names)
    assert evidence['explicit_prescribed_seed_lower_bound']==[False,True]
    assert canonical_bounds(a)==(BASE,False) and canonical_bounds(b)==(BASE,True)
    tests={}
    mutations={
        'wrong_seed_bound_value': b.replace(EXTRA,EXTRA.replace('bound_value = 1','bound_value = 0.9')),
        'wrong_seed_bound_variable': b.replace(EXTRA,EXTRA.replace('bounded_variable = d','bounded_variable = ux')),
        'wrong_seed_boundary': b.replace(EXTRA,EXTRA.replace('boundary = starter','boundary = outer')),
        'wrong_seed_bound_type': b.replace(EXTRA,EXTRA.replace('bound_type = lower','bound_type = upper')),
        'changed_old_value_bound': b.replace('type = VariableOldValueBounds','type = ConstantBounds'),
        'changed_global_upper': b.replace(BASE.split('[upper]')[1].split('[]')[0],BASE.split('[upper]')[1].split('[]')[0].replace('bound_value = 1','bound_value = 2')),
        'missing_prescribed_unit_bc': b.replace(SEED_BC,SEED_BC.replace('value = 1','value = 0.9')),
        'changed_material': b.replace('[Materials]\n','[Materials]\n  altered = true\n',1),
        'duplicate_seed_bound': b.replace(EXTRA,EXTRA+EXTRA),
    }
    for label,text in mutations.items():
        assert text != b,label
        try:
            compare_equation_sections(a,text,names)
        except AssertionError:
            tests[label]=True
        else:
            raise AssertionError('Mutation accepted: '+label)
    out.write_text(json.dumps(dict(passed=True, scope=__doc__,
        actual_deck_positive_control=evidence, rejected_mutations=tests,
        full_physical_audits_still_required=True, application_executed=False,
        mesh_convergence_verified=False, bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out)

if __name__=='__main__': main()
