"""Replay the coupled suite while binding every receipt to one unchanged binary pair."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,shutil,subprocess


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    runtime=Path('.agent-runtime/reference-model/replay');runtime.mkdir(parents=True,exist_ok=True)
    source=Path('validation/reference_model');evidence=Path('validation/evidence/reference-model')
    archive=Path('.archive/20261203-previous-work/superseded-active-receipts/pre-verified-replay');archive.mkdir(parents=True,exist_ok=True)
    for path in evidence.glob('*.json'):
        if not (archive/path.name).exists():shutil.copy2(path,archive/path.name)
    library='moose_app/lib/libfour_phase_fracture-opt.so.0';app='moose_app/four_phase_fracture-opt'
    before={p:digest(p) for p in (library,app)}
    jobs=[['verify_storage_history.py'],['verify_volume_jacobian.py'],['verify_core_flood.py'],['fixed_channel.py'],['verify_pressure_fraction_face.py'],['closed_box.py','--jacobian'],['verify_damage_history.py'],['verify_oblique_channel.py'],['verify_rejected_states.py']]
    def run(job):
        log=runtime/(job[0]+'.log')
        with log.open('w') as stream:result=subprocess.run(['python3',str(source/job[0]),*job[1:]],stdout=stream,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError(str(log))
        return {'command':['python3',str(source/job[0]),*job[1:]],'exit_code':0,'log_sha256':digest(log)}
    with ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(run,jobs))
    after={p:digest(p) for p in (library,app)};assert before==after,'Binary changed during replay'
    names=('storage-history','volume-jacobian','core-flood','fixed-channels','pressure-fraction-face','closed-box-velocity','damage-history','oblique-channels','rejected-states')
    hashes={}
    for name in names:
        path=evidence/(name+'.json');receipt=json.loads(path.read_text());assert receipt['library_sha256']==before[library],name
        hashes[str(path)]=digest(path)
    result={'scope':'completed coupled verification replay on one unchanged executable/library pair; excludes unfinished hydraulic propagation benchmarks','binaries_sha256':before,'commands':records,'evidence_sha256':hashes}
    (evidence/'coupled-replay.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Passed all nine coupled/flow suites with unchanged binary hashes.')

if __name__=='__main__':main()
