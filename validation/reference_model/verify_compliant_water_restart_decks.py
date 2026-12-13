"""Ground repeated water continuation in an executed, field-verified restart.

The first restart reproduces the retained executed input byte for byte. A
second continuation must equal the canonical input constructed from the
original physics at the same new checkpoint. No PDE outcome is inferred.
"""
from pathlib import Path
import argparse
import hashlib
import json
from continue_compliant_water_history import restart_input


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists();paths=[Path(__file__),Path(__file__).with_name('continue_compliant_water_history.py')]
    prefix='physical-grain-checkpoint-water-n24-prefix-r1';native='physical-grain-checkpoint-water-n24-native-r1';full='physical-grain-water-n24-fixed-scaling-three-step-r1';long='physical-grain-water-n24-native-t1-r1'
    records={}
    for name in [prefix,native,full,long]:
        receipt=E/(name+'.json');d=json.loads(receipt.read_text());assert d['exit_code']==0 and d['all_ranks_library_verified'];records[name]=d;paths.append(receipt)
    control=E/'physical-grain-fixed-scaling-native-equivalence-r1.json';assert json.loads(control.read_text())['passed'];paths.append(control)
    source=Path('.agent-runtime/reference-model')/prefix/'flow.i';executed=Path('.agent-runtime/reference-model')/native/'flow.i';p=records[native]['parameters'];checkpoint=Path(p['native_checkpoint_base'])
    first=restart_input(source.read_text(),str(checkpoint)+'-mesh.cpa.gz',checkpoint,.1,.15,False)
    assert first==executed.read_text(),'First restart must reproduce its actual qualified executed input.'
    original=Path('.agent-runtime/reference-model')/full/'flow.i';continued=Path('.agent-runtime/reference-model')/long/'flow.i'
    directory=Path('build/reference-model')/(long+'_cp');steps=sorted((int(q.name.split('-mesh')[0]),q) for q in directory.glob('*-mesh.cpa.gz'));assert steps
    _,mesh=steps[-1];base=Path(str(mesh).removesuffix('-mesh.cpa.gz')).resolve()
    recursive=restart_input(continued.read_text(),mesh,base,1.,10.,True)
    canonical=restart_input(original.read_text(),mesh,base,1.,10.,False)
    assert recursive==canonical,'Repeated continuation must preserve the original physical and numerical input.'
    rejected=[]
    for label,text,was_restart in [('wrong_full_marker',original.read_text(),True),('wrong_native_marker',continued.read_text(),False),('duplicated_start',continued.read_text().replace('[Executioner]\n','[Executioner]\n  start_time = 0.15\n'),True)]:
        try:restart_input(text,mesh,base,1.,10.,was_restart)
        except AssertionError:rejected.append(label)
        else:raise AssertionError('Ambiguous restart input was accepted: '+label)
    generated=Path('build/reference-model')/(a.name+'-recursive.i');assert not generated.exists();generated.write_text(recursive)
    paths.extend([source,executed,original,continued,generated]);sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,executed_first_restart_byte_identical=True,recursive_equals_canonical=True,new_checkpoint=str(base),new_checkpoint_time=1.,target_time=10.,rejected=rejected,PDE_execution_or_propagation_verified=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n');print(out,True)


if __name__=='__main__':main()
