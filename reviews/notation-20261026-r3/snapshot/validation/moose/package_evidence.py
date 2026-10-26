#!/usr/bin/env python3
"""Package raw successful runs and bind them to implementation/toolchain bytes."""
from pathlib import Path
import json,hashlib,shutil,subprocess,platform,os
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'.agent-runtime/implementation-readiness';DEST=Path(__file__).resolve().parent/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 DEST.mkdir(exist_ok=True)
 a=json.loads((DEST.parent/'compiled-evidence.json').read_text());b=json.loads((DEST.parent/'material-bounds-evidence.json').read_text())
 runs=a['runs']+[x['run'] for x in b]
 for run in runs:
  tag=run['tag'];src=OUT/(tag+'.log')
  assert sha(src)==run['log_sha256'],tag
  for suffix in ['.log','.csv']:
   src=OUT/(tag+suffix);shutil.copy2(src,DEST/src.name)
  run['raw_log']='evidence/'+tag+'.log';run['raw_csv']='evidence/'+tag+'.csv'
  run['csv_sha256']=sha(OUT/(tag+'.csv'))
 (DEST.parent/'compiled-evidence.json').write_text(json.dumps(a,indent=2)+'\n')
 (DEST.parent/'material-bounds-evidence.json').write_text(json.dumps(b,indent=2)+'\n')
 for name in ['environment-verify.log','final-build.log','toolchain.log','preservation.json']:
  if (OUT/name).exists():shutil.copy2(OUT/name,DEST/name)
 candidate=ROOT/os.environ.get('MOOSE_FRAMEWORK_PATH','.agent-runtime/moose')
 moose=(candidate if candidate.exists() else OUT/'moose').resolve()
 patch=subprocess.check_output(['git','-C',str(moose),'diff','--','framework/moose.mk'],text=True)
 (DEST/'framework-local.patch').write_text(patch)
 source={}
 for folder in [ROOT/'moose_app',DEST.parent]:
  for p in folder.rglob('*'):
   if not p.is_file() or p.is_symlink() or 'evidence' in p.relative_to(folder).parts or any(x in p.parts for x in ['build','lib','.libs','__pycache__']):continue
   if p.suffix in ['.C','.h','.py','.i','.sh'] or p.name=='Makefile':source[str(p.relative_to(ROOT))]=sha(p)
 binary=ROOT/'moose_app/four_phase_fracture-opt';library=ROOT/'moose_app/lib/libfour_phase_fracture-opt.so.0.0.0'
 metadata=dict(source_sha256=source,executable_sha256=sha(binary),library_sha256=sha(library),
  framework_commit=subprocess.check_output(['git','-C',str(moose),'rev-parse','HEAD'],text=True).strip(),
  framework_library_sha256=sha(moose/'framework/libmoose-opt.so.0'),framework_local_patch_sha256=sha(DEST/'framework-local.patch'),
  build_command='MOOSE_FRAMEWORK_PATH=.agent-runtime/implementation-readiness/moose moose_app/build.sh',
  platform=platform.platform(),python=platform.python_version(),rebuild_required=True)
 (DEST/'implementation-binding.json').write_text(json.dumps(metadata,indent=2)+'\n')
 manifest={str(p.relative_to(DEST.parent)):sha(p) for p in sorted(DEST.rglob('*')) if p.is_file() and p.name!='manifest.json'}
 manifest.update({p.name:sha(p) for p in [DEST.parent/'compiled-evidence.json',DEST.parent/'material-bounds-evidence.json']})
 (DEST/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print('Packaged',len(runs),'successful runs;',len(manifest),'artifacts; sources',len(source))
if __name__=='__main__':main()
