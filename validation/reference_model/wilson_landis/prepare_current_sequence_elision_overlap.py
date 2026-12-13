"""Prepare a current-growth native overlap for the existing elision app.

Retain the full prescribed sequence, independently audited source prefix,
physical rows and solver controls. Only the destination library and its
optional unused fraction-gradient calculation differ. Do not promote from
input checks; require matched advanced fields and all six physical audits.
"""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys

from verify_kgd_bracket_prefix import checked, sha

SOURCE='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
TARGET='c9da357938612ff358132c3dc45de695a745f98daf73c3b662e35a6c8ddc1358'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True)
    parser.add_argument('--steps',type=int,required=True)
    parser.add_argument('--variant',choices=['default','disabled'],required=True)
    parser.add_argument('--name',required=True)
    args=parser.parse_args()
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis')
    source_path=E/(args.source+'.json');source=checked(source_path)
    assert source['library_sha256']==SOURCE and source['exact_prescribed_history_verified']
    old_app=Path(source['parameters']['app']).resolve()
    app=Path('.agent-runtime/fraction-gradient-elision-cohort-r2/moose_app/four_phase_fracture-opt').resolve()
    assert sha(old_app.parent/'lib/libfour_phase_fracture-opt.so.0')==SOURCE
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==TARGET
    compatibility=E/'unused-fraction-gradient-historical-native-compatibility-r1.json'
    c=checked(compatibility)
    assert c['passed'] and c['original_checkpoint_library_sha256']==SOURCE and c['destination_library_sha256']==TARGET
    assert c['maximum_absolute_field_difference']<5e-11
    mapping=Path('provenance/native-unused-gradient-historical-source-map-20261207-r1.json')
    m=json.loads(mapping.read_text());source_files=[];changed=[]
    for rel,digest in m['source_bindings'].items():
        a,b=old_app.parent/rel,app.parent/rel
        assert sha(a)==digest and sha(b)==m['modified_bindings'][rel],rel
        source_files += [a,b]
        if digest!=m['modified_bindings'][rel]:changed.append(rel)
    assert set(changed)=={'src/materials/ADReferenceDamageEnergy.C','include/materials/ADReferenceDamageEnergy.h'}
    extras=set(m['modified_bindings'])-set(m['source_bindings'])
    assert extras==set(m['added_uninstantiated_objects'])
    for rel in extras:
        assert sha(app.parent/rel)==m['modified_bindings'][rel]
        source_files.append(app.parent/rel)
    # Reuse the unchanged audited native-source freezer. Its input-only
    # plan remains preserved separately from the actual candidate recipe.
    native_name=args.name+'-native-plan'
    subprocess.run([sys.executable,str(Path(__file__).with_name('prepare_kgd_sequence_recovery.py')),
                    args.source,'--steps',str(args.steps),'--name',native_name],check=True)
    native_path=E/(native_name+'-input.json');native=checked(native_path)
    before=Path(native['deck']).read_text()
    assert 'VIReducedFieldSplitPreconditioner' not in before
    gradient='    fraction_gradient_property = fracture_water_fraction_gradient\n'
    assert before.count(gradient)==1 and 'compute_fraction_gradients' not in before
    assert before.count('    brinkman_shear = wilson_landis_flux_gradient\n')==1
    assert '    relative_volume_flux_form = true\n' in before
    text=before
    if args.variant=='disabled':
        marker='    type = ADReferenceDamageEnergy\n'
        assert before.count(marker)==1
        text=before.replace(gradient,'').replace(marker,marker+'    compute_fraction_gradients = false\n')
        # Exact inversion without assuming ordering of the kernel fields.
        restored=text.replace('    compute_fraction_gradients = false\n','')
        assert restored==before.replace(gradient,'')
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/args.name
    runtime.mkdir(exist_ok=False);deck=runtime/'flow.i';deck.write_text(text)
    for suffix in ['.e','.csv']:
        destination=B/(args.name+suffix);assert not destination.exists()
        shutil.copyfile(B/(native_name+suffix),destination)
        assert sha(destination)==sha(B/(args.source+suffix))
    p=dict(native['parameters'],name=args.name,app=str(app),fraction_gradient_evaluation=args.variant,
           execution_wall_limit_seconds=1800,native_compatibility_probe_current_growth=True,
           original_checkpoint_library_sha256=SOURCE)
    paths=[Path(__file__),native_path,source_path,compatibility,mapping,Path(native['deck']),deck,
           app,app.parent/'lib/libfour_phase_fracture-opt.so.0',*source_files]
    result=dict(native,scope=__doc__,parameters=p,deck=str(deck),application_executed=False,
        native_input_plan=str(native_path),optimization_overlap_control=True,
        optimization_contract=dict(source_library_sha256=SOURCE,target_library_sha256=TARGET,
                                   app=str(app),mapping=str(mapping),variant=args.variant),
        only_input_changes=['global step limit at next saved state','destination library',
                            'unused gradient request and calculation only for disabled variant'],
        production_adoption_verified=False,
        bindings={**native['bindings'],**{str(path):sha(path) for path in paths}})
    output=E/(args.name+'-input.json');assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n');print(output)


if __name__=='__main__':main()
