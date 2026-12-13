"""Check exact continuous-trace cancellation and conservative penalty work.

These arithmetic controls qualify the independent pure-water mass checker,
not the physical KGD solution or its spatial and temporal accuracy.
"""
from decimal import Decimal, localcontext
from pathlib import Path
import hashlib
import json


def main():
    root = Path('validation/reference_model/wilson_landis')
    evidence = Path('validation/evidence/reference-model')
    output = evidence/'KGD-enrichment-cancellation-controls-r1.json'
    assert not output.exists()
    rows = []
    with localcontext() as context:
        context.prec = 70
        left, right = 1e-23, -1e-23
        jump = left-right
        oracle = Decimal.from_float(left)-Decimal.from_float(right)
        assert abs(Decimal.from_float(jump)-oracle) < Decimal('1e-90')
        for continuous in [0., 1e-6, -1e-6, 1.]:
            raw = (continuous+left)-(continuous+right)
            coefficient = 1e8
            residual_left = coefficient*jump
            residual_right = -residual_left
            work = residual_left*left+residual_right*right
            exact_work = coefficient*jump*jump
            assert residual_left+residual_right == 0.
            assert work > 0 and abs(work-exact_work) <= 1e-15*exact_work
            rows.append(dict(continuous_pressure=continuous,
                direct_enrichment_jump=jump, reconstructed_total_jump=raw,
                conservative_cell_sum=residual_left+residual_right,
                positive_penalty_work=work,
                raw_rate_error=abs(coefficient*(raw-jump))))
        assert all(r['raw_rate_error'] > 3e-16 for r in rows[1:])
        assert coefficient*jump > 3e-16  # Omitting the penalty is detectable.
        assert -coefficient*jump*jump < 0  # Reversing its sign violates work.
    fields = ['maximum_global_mass_defect', 'maximum_continuous_mass_rate_defect',
              'maximum_constitutive_average_defect', 'minimum_volume_pore_fraction']
    paths = [Path(__file__), root/'audit_kgd_stable_enrichment_mass.py']
    comparisons = []
    for suffix in ['31002-r1', '51002-r2']:
        case = 'KGD-constraint-profile-range-mpi4-t0p'+suffix
        raw_path = evidence/(case+'-original-audits-r2-mass.json')
        stable_path = evidence/(case+'-stable-enrichment-mass-r1.json')
        raw, stable = [json.loads(p.read_text()) for p in [raw_path, stable_path]]
        assert stable['passed']
        assert all(stable[k] == raw[k] for k in fields)
        assert stable['face_roundoff_diagnostic']['raw_maximum_explained_within_stable_residual']
        assert stable['maximum_cell_mass_rate_defect'] < 3e-16
        comparisons.append(dict(case=case, raw_passed=raw['passed'], stable_passed=True,
            unchanged_nonfacet_metrics=fields, raw_cell_defect=raw['maximum_cell_mass_rate_defect'],
            stable_cell_defect=stable['maximum_cell_mass_rate_defect']))
        paths.extend([raw_path, stable_path])
    result = dict(passed=True, arithmetic_controls=rows, completed_history_controls=comparisons,
        negative_controls=['lost enrichment jump', 'omitted penalty', 'reversed penalty sign'],
        tolerance_and_physical_solution_unchanged=True, full_KGD_agreement_verified=False,
        bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
