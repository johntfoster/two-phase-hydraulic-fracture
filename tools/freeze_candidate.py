#!/usr/bin/env python3
"""Create a new immutable private review snapshot; never replace an old one."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('--theory-only',action='store_true')
    args=ap.parse_args()
    if '/' in args.name or args.name.startswith('.'):
        ap.error('Use a single new snapshot directory name')
    out=ROOT/'reviews'/args.name/'snapshot'
    if out.exists():
        raise SystemExit('Snapshot already exists; select a new name')
    paths=[]
    for name in ['main.tex','defs.tex','all.bib','.latexmkrc','LICENSES.md',
                 'validation/requirements-local-checks.txt',
                 'validation/fracture_constitutive.py','validation/check_full_constitutive.py',
                 'validation/homogeneous_reference.py','validation/plot_homogeneous.py',
                 'validation/plot_constituent.py','validation/summarize_constituent.py',
                 'validation/evidence/constituent-figure.json',
                 'validation/evidence/constituent-scope.json',
                 'validation/evidence/full-constitutive-extended-2026-10-26.json',
                 'validation/evidence/homogeneous-reference.json',
                 'validation/evidence/homogeneous-figure.json',
                 'references/notes/source-specialization-contract.md',
                 'references/notes/constituent-scope-contract.md',
                 'references/notes/compressible-energy-compatibility-audit.md',
                 'references/notes/capillary-moving-domain-correction.md',
                 'references/notes/full-coupled-fracture-derivation.md',
                 'references/notes/full-constitutive-verification.md',
                 'provenance/parent-theory.json','build/main.pdf','build/main.log','build/main.aux']:
        p=ROOT/name
        if not p.is_file():
            raise SystemExit('Required snapshot input missing: '+name)
        paths.append(p)
    dirs=['sections','figures','licenses','references/parent-theory']
    biot_check=ROOT/'validation/check_matched_biot.py'
    if biot_check.is_file():
        paths.append(biot_check)
    if not args.theory_only:
        dirs+=['moose_app','validation/moose','.agent/shared/skills/setup-moose-conda']
        paths += [ROOT/'validation/README.md',ROOT/'validation/verification-matrix.md',
                  ROOT/'.agent/shared/LICENSE',ROOT/'SUPPLEMENT.md',ROOT/'references/notes/candidate-status-2026-10-26.md',
                  ROOT/'references/notes/implementation-readiness.md',
                  ROOT/'references/notes/moose-implementation-verification.md']
    skip_dirs={'.libs','lib','build','__pycache__','.git'}
    import os
    for name in dirs:
        for base,sub,files in os.walk(ROOT/name):
            sub[:]=[x for x in sub if x not in skip_dirs]
            for name in files:
                p=Path(base)/name
                if p.suffix in {'.o','.lo','.d','.pyc','.la'} or name.endswith('-opt') or name=='four_phase_fracture.yaml':
                    continue
                paths.append(p)
    for p in sorted(set(paths)):
        dest=out/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,dest)
    hashes={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.rglob('*')) if p.is_file()}
    manifest=out/'MANIFEST.json'
    manifest.write_text(json.dumps(hashes,indent=2,sort_keys=True)+'\n')
    ident=hashlib.sha256(manifest.read_bytes()).hexdigest()
    (out/'SNAPSHOT_ID').write_text(ident+'\n')
    for p in out.rglob('*'):
        p.chmod(0o555 if p.is_dir() or p.stat().st_mode & 0o111 else 0o444)
    out.chmod(0o555)
    print(json.dumps({'snapshot':str(out),'snapshot_id':ident,'payloads':len(hashes)},indent=2))


if __name__=='__main__':
    main()
