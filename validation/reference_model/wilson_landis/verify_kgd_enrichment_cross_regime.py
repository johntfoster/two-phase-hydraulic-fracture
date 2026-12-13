"""Qualify symbolic pressure-trace cancellation across completed KGD controls.

The controls include two coarse toughness intervals, the refined startup,
and a viscosity-regime interval. They qualify mass-audit arithmetic only.
"""
from pathlib import Path
import hashlib
import json


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    record = json.loads(path.read_text())
    for source, digest in record.get('bindings', {}).items():
        assert sha(source) == digest, source
    return record


def main():
    evidence = Path('validation/evidence/reference-model')
    output = evidence/'KGD-stable-enrichment-mass-cross-regime-r1.json'
    assert not output.exists()
    paths = [Path(__file__), evidence/'KGD-enrichment-cancellation-controls-r1.json']
    assert checked(paths[-1])['passed']
    rows = []
    unchanged = ['maximum_global_mass_defect', 'maximum_continuous_mass_rate_defect',
        'maximum_constitutive_average_defect', 'minimum_volume_pore_fraction',
        'maximum_initial_field_defect', 'accepted_steps', 'final_time']
    cases = ['KGD-constraint-profile-range-mpi4-t0p31002-r1',
        'KGD-constraint-profile-range-mpi4-t0p51002-r2',
        'KGD-h0p2-prescribed-seed-start-r1',
        'KGD-low-storage-viscosity-profile-t0p15002-r1']
    for case in cases:
        raw_path = evidence/(case+'-original-audits-r2-mass.json')
        stable_path = evidence/(case+'-stable-enrichment-mass-r1.json')
        raw, stable = checked(raw_path), checked(stable_path)
        assert stable['case'] == raw['case'] == case and stable['passed']
        assert all(stable[k] == raw[k] for k in unchanged)
        assert stable['physical_equations_fields_and_acceptance_tolerances_unchanged']
        assert stable['face_roundoff_diagnostic']['raw_maximum_explained_within_stable_residual']
        assert stable['maximum_cell_mass_rate_defect'] < 3e-16
        run_path = evidence/(case+'.json')
        run = checked(run_path)
        rows.append(dict(case=case, regime=run['parameters']['regime'],
            reference_core_spacing=run['parameters']['spacing'],
            viscosity=run['parameters']['viscosity'],
            original_audit_passed=raw['passed'], stable_audit_passed=True,
            raw_local_mass_defect=raw['maximum_cell_mass_rate_defect'],
            stable_local_mass_defect=stable['maximum_cell_mass_rate_defect'],
            unchanged_nonfacet_quantities=unchanged))
        paths.extend([raw_path, stable_path, run_path])
    assert {r['regime'] for r in rows} == {'toughness', 'viscosity'}
    assert {r['reference_core_spacing'] for r in rows} == {.5, .2}
    result = dict(passed=True, scope=__doc__, controls=rows,
        original_failure_preserved=True, physical_equations_and_tolerances_unchanged=True,
        all_other_gates_unchanged=True, full_KGD_agreement_verified=False,
        spatial_or_temporal_convergence_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
