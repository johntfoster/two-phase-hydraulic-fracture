"""Verify the current matrix links and canonical manuscript metadata and bindings."""
from pathlib import Path
import argparse,json,re
from verify_kgd_bracket_prefix import checked,sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    matrix=Path('validation/verification-matrix.md');current=matrix.read_text().split('## Recorded verification families')[0]
    links=re.findall(r'\]\(([^)]+)\)',current);paths=[Path(__file__),matrix]
    for link in links:
        path=(matrix.parent/link).resolve();assert path.is_file(),path
        if path.suffix=='.json':checked(path)
        paths.append(path)
    manifest_path=E/(args.manifest+'.json');manifest=checked(manifest_path)
    assert manifest['passed'] and manifest['figure_count']==len(manifest['figures'])
    assert [row['figure'] for row in manifest['figures']]==list(range(1,manifest['figure_count']+1))
    assert sha('build/main.pdf')==manifest['manuscript_sha256']
    output=E/(args.name+'.json');assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,current_section_links_verified=len(links),
        manuscript_direct_bindings_verified=len(manifest['bindings']),pages=manifest['pages'],figures=manifest['figure_count'],
        manuscript_sha256=manifest['manuscript_sha256'],manuscript_rebuilt=False,
        full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        physical_and_nonlinear_acceptance_unchanged=True,
        bindings={str(path):sha(path) for path in paths+[manifest_path]}),indent=2)+'\n')
    print(output,len(links),len(manifest['bindings']),flush=True)
if __name__=='__main__':main()
