"""Verify that the low-storage probe changes only endpoint and unused-gradient controls."""
from pathlib import Path
import argparse
import json
import re
from verify_kgd_bracket_prefix import checked,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',required=True);parser.add_argument('--case',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    plan_path=Path(args.plan);plan=checked(plan_path)
    reference_path=E/(plan['reference_case']+'.json');reference=checked(reference_path)
    original=Path(reference['command'][reference['command'].index('-i')+1])
    probe=Path('.agent-runtime/reference-model/wilson-landis')/args.case/'flow.i'
    text=probe.read_text();baseline=original.read_text()
    flag='    compute_fraction_gradients = false\n'
    marker='    fraction_property = fracture_water_fraction\n'
    request='    fraction_gradient_property = fracture_water_fraction_gradient\n'
    assert text.count(flag)==1 and text.count(marker)==1 and request not in text
    restored=text.replace(flag,'').replace(marker,marker+request)
    restored,count=re.subn(r'^  end_time = .*$',re.search(r'^  end_time = .*$',baseline,re.M)[0],restored,flags=re.M)
    assert count==1 and restored==baseline
    assert '    brinkman_shear = wilson_landis_flux_gradient\n' in text
    assert plan['source_library_sha256']!=plan['target_library_sha256']
    output=E/(args.name+'.json');assert not output.exists()
    paths=[Path(__file__),plan_path,reference_path,original,probe]
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,case=args.case,
        entire_restored_input_byte_identical_to_qualified_reference=True,
        only_input_differences=['endpoint','disable unused fraction-gradient calculation','remove unused gradient property request'],
        material_parameters_boundary_conditions_rows_and_solver_settings_unchanged=True,
        separate_library_change_requires_ordinary_overlap_and_physical_checks=True,
        named_Wilson_Landis_flow_and_published_correction_retained=True,
        physical_opening_gate9_verified=False,
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output)


if __name__=='__main__':main()
