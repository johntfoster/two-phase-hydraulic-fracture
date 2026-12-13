"""Check experimental pressure-work wiring against qualified fracture decks.

All phase mass, pressure-penalty and paired entropy rows must be unchanged.
This is an input contract; it establishes no coupled solution equivalence.
"""
import argparse
import copy
import json
from pathlib import Path
import re

from prepared_intrinsic_pressure_gradient import adapt
from verify_intrinsic_pressure_operator import sha


def read_parts(text):
    """Read only the flat generated sections used by the adapter."""
    parts={}
    for section in ('Variables','Materials','Kernels','DGKernels','BCs','ScalarKernels'):
        match=re.search(r'^\['+section+r'\]\n(.*?)^\[\]\n',text,flags=re.M|re.S)
        if match is None and section=='ScalarKernels':
            parts[section]={}
            continue
        assert match,section
        entries={}
        for name,content in re.findall(r'^  \[(\w+)\]\n(.*?)^  \[\]\n',match.group(1),flags=re.M|re.S):
            values={}
            for line in content.splitlines():
                if not line.strip() or line.lstrip().startswith('#'):continue
                row=re.fullmatch(r'    (\w+) = (.*)',line)
                assert row,(section,name,line)
                values[row.group(1)]=row.group(2)
            entries[name]=values
        parts[section]=entries
    return parts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True)
    args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model'); output=evidence/(args.name+'.json')
    assert not output.exists()
    records=[];paths=[Path(__file__),Path('validation/reference_model/prepared_intrinsic_pressure_gradient.py')]
    for case in ('physical-stiff-water-low-permeability-n24-component-gauge-r1',
                 'both-phase-ev-gas-water-n24-four-step-r1'):
        receipt=evidence/(case+'.json'); source=Path('.agent-runtime/reference-model')/case/'flow.i'
        run=json.loads(receipt.read_text())
        assert run['exit_code']==0 and run['input_sha256']==sha(source)
        old=read_parts(source.read_text()); new=adapt(copy.deepcopy(old))
        assert new['Variables']==old['Variables'] and new['Kernels']==old['Kernels']
        assert new['ScalarKernels']==old['ScalarKernels']
        changed_faces=[]; changed_materials=[]
        for name,value in old['DGKernels'].items():
            changed=new['DGKernels'][name]
            if value['type']=='ADFracturePressureFractionFace':
                expected=dict(value,type='ADFracturePressureJumpFace',
                    pressure='eg_pressure_enrichment_'+value['pressure'][-1])
                assert changed==expected
                changed_faces.append(name)
            else:assert changed==value,name
        assert len(new['DGKernels'])==len(old['DGKernels'])
        for name,value in old['Materials'].items():
            changed=new['Materials'][name]
            expected=dict(value)
            if name=='active': expected['compute_fraction_gradients']='false'
            elif value['type']=='ADFractureFluidBalance':
                del expected['fraction_gradient_property']
                expected['pressure_gradient_property']='intrinsic_pressure_gradient_'+value['phase']
            assert changed==expected,name
            if changed!=value:changed_materials.append(name)
        assert all(new['BCs'][name]==value for name,value in old['BCs'].items())
        assert len(new['BCs'])-len(old['BCs'])==len(changed_faces)
        assert len(new['Materials'])-len(old['Materials'])==len(changed_faces)//2
        negatives=[]
        for error in ('nonclosed_wall','relative_flux','legacy_shear','remaining_gradient_consumer'):
            bad=copy.deepcopy(old)
            flow=next(v for v in bad['Materials'].values() if v.get('type')=='ADFractureFluidBalance')
            if error=='nonclosed_wall':
                velocity=flow['velocity'].strip("'").split()[0]
                bc=next(v for v in bad['BCs'].values() if v.get('variable')==velocity)
                bc['boundary']="'left right bottom'"
            elif error=='relative_flux':flow['relative_volume_flux_form']='true'
            elif error=='legacy_shear':flow['brinkman_shear']='wilson_landis_flux_gradient'
            else:bad['Materials']['other_consumer']=dict(type='ADParsedMaterial',
                material_property_names='fracture_water_fraction_gradient')
            try:adapt(bad)
            except AssertionError:negatives.append(dict(defect=error,rejected=True))
            else:raise AssertionError('Invalid input accepted: '+error)
        records.append(dict(case=case,changed_pressure_faces=changed_faces,
            changed_materials=changed_materials,all_mass_pressure_penalty_and_entropy_rows_unchanged=True,
            new_exterior_rows=len(changed_faces),rejection_controls=negatives))
        paths += [receipt,source]
    result=dict(passed=True,scope=__doc__,records=records,
        compiled_operator_or_coupled_trajectory_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':main()
