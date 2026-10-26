#!/usr/bin/env python3
"""Compare manuscript-only prose edits against an immutable prior copy."""
import argparse,collections,hashlib,json,re
from pathlib import Path

def fingerprint(text):
    return {
      'commands':dict(sorted(collections.Counter(re.findall(r'\\[A-Za-z@]+\*?',text)).items())),
      'digits':dict(sorted(collections.Counter(re.findall(r'\d+(?:\.\d+)?',text)).items())),
      'displays':re.findall(r'\\begin\{(equation\*?|align\*?|gather\*?)\}(.*?)\\end\{\1\}',text,re.S),
      'inline_dollar':re.findall(r'(?<!\\)\$(.*?)(?<!\\)\$',text,re.S),
      'inline_parenthesis':re.findall(r'\\\((.*?)\\\)',text,re.S),
      'labels_refs_cites':re.findall(r'\\(?:label|eqref|ref|cite[a-z]*)\s*(?:\[[^\]]*\])?\{[^}]*\}',text),
      'environments':re.findall(r'\\(?:begin|end)\{[^}]*\}',text)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('before');ap.add_argument('after');ap.add_argument('--output',required=True);args=ap.parse_args()
    a,b=Path(args.before),Path(args.after)
    files=['main.tex','defs.tex']+[str(p.relative_to(a)) for p in sorted((a/'sections').glob('*.tex'))]
    checks={};changes=[]
    for f in files:
        x,y=(a/f).read_text(),(b/f).read_text();fx,fy=fingerprint(x),fingerprint(y)
        checks[f]={k:fx[k]==fy[k] for k in fx}
        if x!=y:changes.append(f)
    frozen=[]
    for directory in ['validation','moose_app','figures','references/parent-theory']:
        for p in (a/directory).rglob('*'):
            if p.is_file() and p.suffix not in {'.pyc'} and '__pycache__' not in p.parts:
                frozen.append(p.relative_to(a))
    frozen+=[Path('all.bib')]
    mismatches=[str(f) for f in frozen if not (b/f).is_file() or hashlib.sha256((a/f).read_bytes()).digest()!=hashlib.sha256((b/f).read_bytes()).digest()]
    result={'changed_manuscript_files':changes,'structural_invariants':checks,'scientific_payloads_checked':len(frozen),'scientific_payload_mismatches':mismatches,'passed':all(all(v.values()) for v in checks.values()) and not mismatches,'scope':'Structural and numerical invariants; claim equivalence additionally requires manual diff review.'}
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));raise SystemExit(0 if result['passed'] else 1)
if __name__=='__main__':main()
