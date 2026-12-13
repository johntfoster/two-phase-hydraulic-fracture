"""Check the scalar/field scaling permutation against recorded factors.

The pinned scaling code consumes a vector in spatial-field-then-scalar order,
while its flattened factors use system variable numbers. The recorded input
puts the pressure gauge before damage. Use the first reported scale pair to
predict both later pairs under that permutation. The tolerance accounts only
for six-significant-digit printed factors; physical field gates are unchanged.
"""
from pathlib import Path
import hashlib
import json
import re


def main():
    E = Path('validation/evidence/reference-model')
    analysis_path = E/'physical-water-halfstep-zero-update-cutbacks-r1-analysis-r1.json'
    analysis = json.loads(analysis_path.read_text())
    assert analysis['passed'] and analysis['Newton_updates_performed'] == 0
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p, h in analysis['bindings'].items():
        assert sha(p) == h, p
    factors = analysis['automatic_scaling_factors']
    deck = Path('.agent-runtime/reference-model/physical-water-halfstep-zero-update-cutbacks-r1/flow.i')
    text = deck.read_text().split('[Variables]\n', 1)[1].split('[AuxVariables]', 1)[0]
    names = re.findall(r'^  \[([^\]]+)\]', text, re.M)
    assert names == ['ux', 'uy', 'vwx', 'vwy', 'pw', 'pressure_cell', 'pressure_gauge', 'd']
    system_path = Path('.agent-runtime/moose/framework/src/systems/SystemBase.C')
    system = system_path.read_text()
    assert 'factors[j] /= inverse_scaling_factors[p];' in system
    assert 'auto offset = field_variables.size();' in system
    assert '1. / inverse_scaling_factors[offset + i] * scalar_variables[i]->scalingFactor()' in system
    nonlinear_path = Path('.agent-runtime/moose/framework/src/systems/NonlinearSystemBase.C')
    nonlinear = nonlinear_path.read_text()
    assert 'flattened_inverse_scaling_factors[i] = inverse_scaling_factors[_var_to_group_var[i]];' in nonlinear
    assert 'applyScalingFactors(flattened_inverse_scaling_factors);' in nonlinear
    # At unit initial scales, the swapped first factors identify inverse row maxima.
    damage_row_max = 1/factors[0]['pressure_gauge']
    gauge_row_max = 1/factors[0]['d']
    predictions = []
    for before, after in zip(factors, factors[1:]):
        predicted = dict(d=before['d']/(before['pressure_gauge']*gauge_row_max),
                         pressure_gauge=before['pressure_gauge']/(before['d']*damage_row_max))
        errors = {key: abs(value-after[key])/abs(after[key]) for key, value in predicted.items()}
        predictions.append(dict(predicted=predicted, observed={key: after[key] for key in predicted},
                                relative_printed_factor_errors=errors))
    maximum = max(value for row in predictions for value in row['relative_printed_factor_errors'].values())
    passed = maximum < 2e-5
    report = dict(scope=__doc__, passed=passed, system_declaration_order=names,
                  field_then_scalar_order=[name for name in names if name != 'pressure_gauge']+['pressure_gauge'],
                  predictions=predictions, maximum_relative_printed_factor_error=maximum,
                  printed_factor_gate=2e-5, physical_field_gate_unchanged=5e-11,
                  corrected_order_coupled_qualification_pending=True,
                  full_cause_of_original_large_residual_established=False,
                  bindings={str(p): sha(p) for p in [Path(__file__), analysis_path, deck,
                                                    system_path, nonlinear_path]})
    out = E/'scalar-field-scaling-order-mechanism-r1.json'
    assert not out.exists()
    out.write_text(json.dumps(report, indent=2)+'\n')
    print(out, passed, maximum)
    assert passed


if __name__ == '__main__':
    main()
