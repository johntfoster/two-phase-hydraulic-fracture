"""Correct inherited figure-count metadata after checking the actual PDF and labels.

Preserve the original manifest and every scientific, source and artifact
binding. This metadata correction performs no manuscript edit or rebuild.
"""
from pathlib import Path
import hashlib,json,re
import fitz

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
    E=Path('validation/evidence/reference-model')
    prior_path=E/'KGD-third-matched-mesh-r1-manuscript.json';prior=json.loads(prior_path.read_text())
    for path,digest in prior['bindings'].items():assert sha(path)==digest,path
    pdf_path=Path('build/main.pdf');assert sha(pdf_path)==prior['manuscript_sha256']
    pdf=fitz.open(pdf_path);aux=Path('build/main.aux').read_text();fls=Path('build/main.fls').read_text()
    records=prior['figures'];count=len(records)
    assert count==16 and prior['figure_count']==15 and len(pdf)==prior['pages']==76
    assert [row['figure'] for row in records]==list(range(1,count+1))
    labels=re.findall(r'\\newlabel\{(fig:[^}]+)\}\{\{(\d+)\}\{(\d+)\}',aux)
    assert len(labels)==count and {row[0] for row in labels}=={row['label'] for row in records}
    for row in records:
        assert (row['label'],str(row['figure']),str(row['page'])) in labels
        assert sha(row['artifact'])==row['sha256'] and row['artifact'] in fls
        assert re.search(r'Figure\s+'+str(row['figure'])+r':',pdf[row['page']-1].get_text())
    output=E/'KGD-third-matched-mesh-r2-manuscript.json';assert not output.exists()
    paths=[prior_path,Path(__file__)]
    result=dict(prior,scope=__doc__,figure_count=count,previous_manifest=str(prior_path),previous_manifest_historical=True,
        inherited_figure_count=prior['figure_count'],figure_count_metadata_corrected=True,
        actual_aux_figure_labels_and_PDF_captions_verified=True,source_and_scientific_artifacts_changed=False,
        manuscript_rebuilt=False,prior_direct_bindings_verified=len(prior['bindings']),
        bindings={**prior['bindings'],**{str(path):sha(path) for path in paths}})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,'figures',count,'bindings',len(result['bindings']),flush=True)
if __name__=='__main__':main()
