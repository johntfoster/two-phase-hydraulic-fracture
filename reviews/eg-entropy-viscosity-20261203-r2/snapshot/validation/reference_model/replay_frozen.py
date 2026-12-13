"""Verify a frozen review payload and replay an input using its archived app library."""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess


def main():
    p=argparse.ArgumentParser();p.add_argument('--snapshot',type=Path,required=True)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--output-base',type=Path,required=True);args=p.parse_args()
    snapshot=args.snapshot.resolve();manifest=snapshot.parent/'manifest.json'
    identifier=hashlib.sha256(manifest.read_bytes()).hexdigest()
    assert identifier==(snapshot.parent/'snapshot-id.txt').read_text().strip(),'Manifest identifier mismatch'
    entries=json.loads(manifest.read_text())
    for name,digest in entries.items():
        path=snapshot/name;assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
    input_path=(snapshot/args.input).resolve();input_name=str(input_path.relative_to(snapshot))
    assert input_name in entries,'Replay input is not in the immutable manifest'
    app=snapshot/'moose_app/four_phase_fracture-opt';library=snapshot/'moose_app/lib/libfour_phase_fracture-opt.so.0'
    assert (snapshot/'share/moose/data').is_dir(),'Frozen app requires snapshot/share/moose/data'
    base=args.output_base.resolve();assert snapshot not in base.parents,'Write replay output outside the snapshot'
    base.parent.mkdir(parents=True,exist_ok=True);log=base.with_suffix('.log')
    env=os.environ.copy();env['LD_PRELOAD']=str(library);env['LD_DEBUG']='libs'
    # DT_RPATH takes precedence over LD_LIBRARY_PATH; preload the archived SONAME.
    with log.open('w') as stream:
        result=subprocess.run([str(app),'--n-threads=1','-i',str(input_path),'Outputs/file_base='+str(base)],env=env,stdout=stream,stderr=subprocess.STDOUT)
    message=log.read_text();loaded=bool(re.search(r'calling init:\s*'+re.escape(str(library)),message))
    receipt={'snapshot':identifier,'manifest_files_verified':len(entries),'input':input_name,
        'app_sha256':hashlib.sha256(app.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256(library.read_bytes()).hexdigest(),
        'archived_library_initialization_verified':loaded,'exit_code':result.returncode,'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()}
    base.with_suffix('.replay.json').write_text(json.dumps(receipt,indent=2)+'\n')
    assert result.returncode==0 and loaded,receipt
    print('Verified frozen library initialization and completed replay:',base)

if __name__=='__main__':main()
