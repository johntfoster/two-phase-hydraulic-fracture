"""Compare numerical proximal stiffnesses using the checked Q1 mass integral."""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    source = E / 'moving-water-static-proximal-selected-curvature-r1.json'
    source_result = checked(source)
    assert source_result['mass_quadrature_control_passed']
    assert not source_result['passed'] and not source_result['selected_direction_positive']
    mass = source_result['exact_reference_damage_increment_L2_squared']
    rows = []
    for dt in [1., .01, .001, .0001]:
        curvatures = [r['fixed_pressure_curvature'] + mass / dt
                      for r in source_result['midpoint_curvatures']]
        rows.append(dict(numerical_dt=dt, damage_mass_stiffness=1/dt,
                         predicted_selected_curvatures=curvatures,
                         all_selected_curvatures_positive=all(c > 0 for c in curvatures)))
    assert not rows[0]['all_selected_curvatures_positive']
    assert not rows[1]['all_selected_curvatures_positive']
    assert rows[2]['all_selected_curvatures_positive']
    output = E / 'moving-water-static-proximal-stiffness-comparison-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=True,
        original_unit_stiffness_failure_preserved=True,
        reference_damage_increment_L2_squared=mass, comparisons=rows,
        proposed_next_numerical_dt=.001,
        changed_stiffness_needs_fresh_invariant_and_coarse_controls=True,
        complete_Hessian_positive=False, fine_solve_authorized_by_this_alone=False,
        physical_initialization_qualified=False, physical_opening_gate9_qualified=False,
        bindings={str(p):sha(p) for p in [Path(__file__),source]}), indent=2) + '\n')
    print(output, rows, flush=True)


if __name__ == '__main__':
    main()
