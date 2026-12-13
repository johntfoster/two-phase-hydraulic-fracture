"""Test pressure-row scaling with the original nonlinear and physical gates.

Keep the same finite material, pressure/saturation reduction, physical inputs,
prepared crack and damage-row scaling. Multiply only the CG/P0 pressure equation
row scales by the stated positive factor. This changes numerical weighting, not
the exact equations. Physical acceptance requires the original independent
damage, phase mass, admissibility and work audits.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import re
import resource
import shutil
import sys
from capture_wl_diagnostic_states import sha

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture');parser.add_argument('--name',required=True)
    parser.add_argument('--factor',type=float,default=.1)
    parser.add_argument('--end',type=float,default=10.)
    parser.add_argument('--cpu',type=int,default=14)
    parser.add_argument('--input-only',action='store_true')
    a=parser.parse_args();assert 0<a.factor<1
    E=Path('validation/evidence/reference-model');source=E/(a.capture+'.json')
    capture=json.loads(source.read_text());assert capture['passed']
    for path,digest in capture['bindings'].items():assert sha(path)==digest,path
    p=copy.deepcopy(capture['parameters'])
    assert p['nl_abs_tol']==1e-12 and p['nl_rel_tol']==1e-11
    assert p['beta_s']==0 and p['water_bulk']==0 and p['regime']=='toughness'
    assert p['initial_dt']<=a.end<=p['end']
    original=Path(capture['packet']).parent/'source-input.i';old=original.read_text()
    rows={}
    def scaled(match):
        body=match[2];name=match[1];value=re.search(r'^    scaling = (.+)$',body,re.M)
        assert value and float(value[1])==p['residual_row_scaling'][name]
        rows[name]=dict(original=float(value[1]),revised=float(value[1])*a.factor)
        body=re.sub(r'^    scaling = .+$','    scaling = '+repr(rows[name]['revised']),body,flags=re.M)
        return '  ['+name+']\n'+body+'  []'
    variables=re.search(r'^\[Variables\]\n.*?^\[\]\n',old,re.M|re.S).group()
    revised,count=re.subn(r'^  \[(pw|pressure_cell)\]\n(.*?)^  \[\]',scaled,variables,flags=re.M|re.S)
    assert count==2 and set(rows)=={'pw','pressure_cell'}
    assert old.count(variables)==1
    text=old.replace(variables,revised,1)
    text,count=re.subn(r'^  end_time = .+$','  end_time = '+repr(a.end),text,flags=re.M);assert count==1
    restored=text.replace(revised,variables,1)
    restored=re.sub(r'^  end_time = .+$',re.search(r'^  end_time = .+$',old,re.M).group(),restored,flags=re.M)
    assert restored==old
    R=Path('.agent-runtime/reference-model/wilson-landis')/a.name
    B=Path('build/reference-model/wilson-landis')/a.name
    assert not R.exists() and not B.with_suffix('.e').exists() and not (E/(a.name+'.json')).exists()
    R.mkdir();deck=R/'flow.i';deck.write_text(text)
    for name,row in rows.items():p['residual_row_scaling'][name]=row['revised']
    p.update(name=a.name,end=a.end,comparison_end=a.end/p['time_scale'],mpi_ranks=1,
             pressure_row_scaling_factor=a.factor,physics_changed=False,
             independent_damage_abs_gate=1e-12,native_recovery_used=False,
             initialization='fresh inventories from the identical zero-pressure preparation')
    app=Path(p['app']).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library)==capture['source_worker_witnesses_before_and_after']['workers'][0]['library_sha256']
    prepared=E/(p['prepared_case']+'.json');prep=json.loads(prepared.read_text())
    field=Path('build/reference-model/wilson-landis')/(p['prepared_case']+'.e')
    assert prep['exit_code']==0 and prep['library_sha256']==sha(library)
    assert sha(field)==p['prepared_exodus_sha256']==prep['bindings'][str(field)]
    manifest=R/'input-control.json'
    manifest.write_text(json.dumps(dict(scope=__doc__,parameters=p,input_sha256=sha(deck),
        rows=rows,restored_input_identical=True,original_nonlinear_tolerances_retained=True,
        physical_gates_weakened=False,bindings={str(v):sha(v) for v in [Path(__file__),source,original,deck,prepared,field,library]}),indent=2)+'\n')
    if a.input_only:print(manifest,flush=True);return
    assert shutil.disk_usage('.').free>2*1024**3
    resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3));os.sched_setaffinity(0,{a.cpu})
    mpi_case_runner.RANKS=1;p.update(physical_case_manifest=str(manifest),mpi_entrypoint_source=str(Path(__file__).resolve()),mpi_entrypoint_sha256=sha(__file__))
    mpi_case_runner.run(app,deck,B,R,a.name,p)


if __name__=='__main__':main()
