"""Qualify common-region sampling and unchanged hydraulic recipe controls.

These checks execute readers and prepare inputs. They supply no new solution,
outer-mesh accuracy estimate or measured execution speedup.
"""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from common_core_quadrature import common_quadrature
from compare_joint_startup_scales import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    control_path = evidence/'KGD-common-core40-same-field-control-r1.json'
    control = checked(control_path)
    assert control['same_field_control'] and control['diagnostic_completed']
    assert control['integration_domain'] == dict(reference_x=[0, 40.], reference_y=[0, 4.], area=160.)
    assert all(m['absolute_reference_core_L2_difference'] == 0
        for row in control['records'] for m in row['metrics'].values())
    fields = Fields(control['coarse_case'])
    core = RectangularCore(fields.X, 40., 4.)
    integral = sum(float(weights@(x**4*y**4)) for x, y, weights in common_quadrature(core, core))
    exact = 40.**5*4.**5/25.
    np.testing.assert_allclose(integral, exact, rtol=2e-14, atol=0)
    for width in [0., 40.1, fields.p['core_half_width']+1.]:
        try:
            RectangularCore(fields.X, width, 4.)
        except ValueError:
            pass
        else:
            raise AssertionError('A nonpositive, non-edge or out-of-core width was accepted.')
    recipe_path = evidence/'KGD-extent-loading-recipe-same-preparation-control-r2-input.json'
    recipe = checked(recipe_path)
    source_path = evidence/(recipe['source_execution']+'.json')
    source = checked(source_path)
    original = Path(source['command'][source['command'].index('-i')+1])
    assert Path(recipe['deck']).read_bytes() == original.read_bytes()
    assert recipe['parameters']['prepared_case'] == source['parameters']['prepared_case']
    assert recipe['parameters']['core_half_width'] == source['parameters']['core_half_width']
    assert recipe['actual_source_core_width'] == recipe['actual_prepared_core_width']
    # The actual script must reject an integration region beyond either mesh.
    negative_name = args.name+'-invalid-width'
    command = [sys.executable, str(Path(__file__).with_name('compare_kgd_common_region.py')),
        '--coarse-summary', 'KGD-h0p5-monitored-large-start-r1-constraint-audits-r1-execution',
        '--fine-summary', 'KGD-h0p5-monitored-large-start-r1-constraint-audits-r1-execution',
        '--coarse-initial-transfer', 'KGD-h0p5-monitored-large-start-r1-initial-transfer-r1',
        '--fine-initial-transfer', 'KGD-h0p5-monitored-large-start-r1-initial-transfer-r1',
        '--same-field-control', '--times', '0', '0.01002',
        '--comparison-core-width', '121', '--name', negative_name]
    rejected = subprocess.run(command, capture_output=True, text=True)
    assert rejected.returncode != 0 and 'AssertionError' in rejected.stderr
    assert 'a.comparison_core_width <= min' in rejected.stderr
    assert not (evidence/(negative_name+'.json')).exists()
    paths = [Path(__file__), control_path, recipe_path, source_path, original,
        Path(recipe['deck']), fields.receipt_path, fields.exodus]
    paths += [Path(__file__).with_name(n+'.py') for n in
        ['compare_kgd_common_region', 'prepare_kgd_extent_loading', 'common_core_quadrature',
         'rectangular_core_lookup', 'circular_kgd_fields', 'compare_joint_startup_scales']]
    result = dict(scope=__doc__, passed=True, same_field_difference_exactly_zero=True,
        degree_four_tensor_polynomial_integral=dict(measured=integral, exact=exact),
        three_invalid_core_geometries_rejected=True,
        actual_out_of_core_command=dict(command=command, exit_code=rejected.returncode,
            stderr=rejected.stderr), same_preparation_deck_byte_identical=True,
        authoritative_recipe_control=str(recipe_path),
        superseded_recipe_control='KGD-extent-loading-recipe-same-preparation-control-r1-input.json; superseded after adding a same-spacing guard and direct source-field binding',
        candidate_hydraulic_accuracy_verified=False, runtime_speedup_measured=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
