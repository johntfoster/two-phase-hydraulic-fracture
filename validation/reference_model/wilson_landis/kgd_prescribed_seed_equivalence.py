"""Recognize only the explicit lower bound redundant with prescribed seed d=1.

This is input equivalence, not a waiver of the exact saved seed or KKT audits.
Every input must still pass its own full-history physical audits.
"""
from compare_joint_startup_scales import section

EXTRA = ('  [prescribed_seed_lower]\n    type = ConstantBounds\n'
    '    variable = bounds_dummy\n    bounded_variable = d\n'
    '    boundary = starter\n    bound_type = lower\n    bound_value = 1\n  []\n')
BASE = ('[Bounds]\n  [lower]\n    type = VariableOldValueBounds\n'
    '    variable = bounds_dummy\n    bounded_variable = d\n'
    '    bound_type = lower\n  []\n  [upper]\n'
    '    type = ConstantBounds\n    variable = bounds_dummy\n'
    '    bounded_variable = d\n    bound_type = upper\n'
    '    bound_value = 1\n  []\n[]\n')
SEED_BC = ('  [starter]\n    type = DirichletBC\n    variable = d\n'
    '    boundary = starter\n    value = 1\n  []\n')


def canonical_bounds(text):
    bounds = section(text, 'Bounds')
    assert bounds in (BASE, BASE[:-3]+EXTRA+'[]\n'), 'Unqualified damage bound change'
    bcs = section(text, 'BCs')
    assert bcs.count(SEED_BC) == 1, 'Require the existing exact prescribed unit seed'
    return BASE, bounds != BASE


def compare_equation_sections(left, right, sections):
    normalized = []
    for name in sections:
        if name == 'Bounds':
            a, an = canonical_bounds(left)
            b, bn = canonical_bounds(right)
            assert a == b
            normalized = [an, bn]
        else:
            assert section(left, name) == section(right, name), name
    return dict(explicit_prescribed_seed_lower_bound=normalized,
        only_normalization='Exact ConstantBounds lower d=1 on prescribed starter; original old-value lower and unit upper retained',
        exact_seed_and_all_physical_audits_required=True)
