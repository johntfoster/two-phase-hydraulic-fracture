"""Summarize qualified early KGD mesh comparisons without inferring a rate."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_kgd_bracket_prefix import checked, sha


def main():
    evidence = Path('validation/evidence/reference-model')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparisons', nargs='+', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    sources = args.comparisons
    records = []
    paths = [Path(__file__)]
    for name in sources:
        path = evidence / (name + '.json')
        result = checked(path)
        assert result['passed'] and result['same_loaded_library']
        assert result['all_inherited_normalized_time_schedules_match']
        paths.append(path)
        coarse, fine = result['records']
        assert coarse['parameters']['spacing'] == 0.5
        assert fine['parameters']['spacing'] == 0.2
        assert coarse['normalized_time_history'] == fine['normalized_time_history']
        records.append(dict(normalized_volume=result['matched_normalized_volume'],
            coarse_case=coarse['case'], fine_case=fine['case'],
            coarse_pressure=coarse['inlet_pressure_over_sigma0'],
            fine_pressure=fine['inlet_pressure_over_sigma0'],
            relative_pressure_change=result['mesh_comparison']['inlet_pressure_over_sigma0']['relative_difference'],
            relative_tip_change=result['mesh_comparison']['tip']['relative_difference'],
            coarse_damage_energy_per_contour_length=coarse['damage_energy_per_contour_length_over_nominal_Gc'],
            fine_damage_energy_per_contour_length=fine['damage_energy_per_contour_length_over_nominal_Gc']))
    assert all(b['normalized_volume'] > a['normalized_volume'] for a, b in zip(records, records[1:]))
    output = evidence / (args.name + '.json')
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, records=records,
        finding='Pressure and contour-energy sensitivity are recorded at each matched early stage; these are two-mesh comparisons.',
        mesh_convergence_rate_verified=False,
        late_pressure_gap_cause_proven=False,
        full_KGD_agreement_verified=False,
        no_material_or_solver_parameters_changed=True,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
