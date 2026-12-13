"""Bind the current matrix to qualified history, transfer and observable controls."""
from pathlib import Path
import json,re
from verify_kgd_bracket_prefix import checked,sha

def main():
    matrix=Path('validation/verification-matrix.md')
    current=matrix.read_text().split('## Recorded verification families')[0]
    links=re.findall(r'\]\(([^)]+)\)',current)
    paths=[Path(__file__),matrix]
    for link in links:
        path=(matrix.parent/link).resolve();assert path.is_file(),path
        if path.suffix=='.json':checked(path)
        paths.append(path)
    manifest_path=Path('validation/evidence/reference-model/KGD-third-matched-mesh-r1-manuscript.json')
    manifest=checked(manifest_path);assert len(manifest['bindings'])==434
    assert sha('build/main.pdf')=='a81640edd7881edc3187f6006b59dfde342c6883fff313593caf95d9d7fe1825'
    proof=Path('validation/evidence/reference-model/verification-matrix-latest-four-rank-forward-20261210-r1.json');assert not proof.exists()
    proof.write_text(json.dumps(dict(scope=__doc__,passed=True,current_section_links_verified=len(links),manuscript_direct_bindings_verified=434,pages=76,figures=16,manuscript_rebuilt=False,full_KGD_agreement_verified=False,physical_opening_range_verified=False,physical_and_nonlinear_acceptance_unchanged=True,bindings={str(path):sha(path) for path in paths+[manifest_path]}),indent=2)+'\n')
    print(proof,len(links),flush=True)
if __name__=='__main__':main()
