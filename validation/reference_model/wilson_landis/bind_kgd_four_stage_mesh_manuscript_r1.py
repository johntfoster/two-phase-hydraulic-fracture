"""Bind four audited matched-history KGD mesh stages in the live manuscript."""
from pathlib import Path
import argparse,hashlib,json,re,shutil
import fitz

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def checked(path):
    result=json.loads(Path(path).read_text())
    for item,digest in result.get('bindings',{}).items():assert sha(item)==digest,item
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--rendered-pages-inspected',action='store_true');args=parser.parse_args()
    E=Path('validation/evidence/reference-model');prior_path=E/'KGD-third-matched-mesh-r2-manuscript.json'
    prior=json.loads(prior_path.read_text());predecessor=Path('.archive/KGD-four-stage-mesh-paper-predecessor-20261211-r1')
    preservation_path=predecessor/'snapshot-manifest.json';preservation=json.loads(preservation_path.read_text())
    for row in preservation['files']:assert sha(row['archived'])==row['sha256']
    assert sha(prior_path)==sha(predecessor/prior_path)
    allowed={'sections/kgd_onset_window_checks.tex',*['build/main.'+suffix for suffix in ['pdf','aux','log','fls']]}
    changed=[]
    for path,digest in prior['bindings'].items():
        if sha(path)!=digest:
            relative=str(Path(path).resolve().relative_to(Path.cwd()));assert relative in allowed,relative;changed.append(relative)
    receipts=[E/(name+'.json') for name in ['KGD-matched-mesh-comparison-through0p272743-r1','KGD-matched-mesh-damage-wakes-through0p272743-r1','KGD-matched-mesh-through0p272743-r1-owner-execution','KGD-matched-mesh-four-stage-summary-r1','KGD-matched-mesh-published-pressure-four-stage-r1']]
    reports=[checked(path) for path in receipts]
    assert all(report.get('passed',report.get('evaluation_completed',False)) for report in reports)
    comparison,wake,owner,summary,published=reports
    assert len(summary['records'])==len(published['records'])==4
    assert comparison['all_inherited_normalized_time_schedules_match'] and comparison['same_loaded_library']
    source=Path('sections/kgd_onset_window_checks.tex').read_text()
    for i,(row,reference) in enumerate(zip(summary['records'],published['records'])):
        assert row['normalized_volume']==reference['normalized_volume']
        parts=[format(row['normalized_volume'],'.6f'),format(row['coarse_pressure'],'.6f'),format(row['fine_pressure'],'.6f'),
            '$'+format(100*row['relative_pressure_change'],'+.2f')+'$',
            '$'+format(100*row['relative_tip_change'],'+.'+str([4,3,2,2][i])+'f')+'$',
            format(row['coarse_damage_energy_per_contour_length'],'.5f'),format(row['fine_damage_energy_per_contour_length'],'.5f'),
            '$'+format(100*reference['meshes'][1]['signed_relative_midpoint_difference'],'+.2f')+'$']
        assert ' & '.join(parts) in source,parts
    assert published['records'][-1]['meshes'][1]['inside_extracted_stroke']
    assert not published['records'][-1]['meshes'][0]['inside_extracted_stroke']
    assert '7.08\\%' in source and 'neither a convergence rate' in source
    pdf=fitz.open('build/main.pdf');old=fitz.open(predecessor/'build/main.pdf')
    aux=Path('build/main.aux').read_text();old_aux=(predecessor/'build/main.aux').read_text();fls=Path('build/main.fls').read_text()
    pages=[' '.join(page.get_text().split()) for page in pdf]
    figures=[]
    for record in prior['figures']:
        assert sha(record['artifact'])==record['sha256'] and record['artifact'] in fls
        match=re.search(r'\\newlabel\{'+re.escape(record['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux)
        assert match and int(match[1])==record['figure']
        page=int(match[2]);assert re.search(r'Figure\s+'+str(record['figure'])+':',pages[page-1])
        figures.append(dict(record,page=page))
    assert prior['figure_count']==len(figures)==16
    table=re.search(r'\\newlabel\{tab:kgd-matched-mesh-stages\}\{\{([^}]+)\}\{(\d+)\}',aux);assert table
    table_page=int(table[2]);assert '0.152412' in pages[table_page-1] and '0.140354' in pages[table_page-1]
    for label,number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',old_aux):
        assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
    log=Path('build/main.log').read_text()
    assert not any(value in log for value in ['Undefined control sequence','Fatal error','Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
    pixel=lambda page:hashlib.sha256(page.get_pixmap().samples).hexdigest()
    for before,after in zip(prior['figures'][:13],figures[:13]):assert pixel(old[before['page']-1])==pixel(pdf[after['page']-1])
    old_title=' '.join(old[0].get_text().split());new_title=pages[0]
    date_pattern=r'December \d{1,2}, 2026'
    assert re.sub(date_pattern,'DOCUMENT_DATE',old_title)==re.sub(date_pattern,'DOCUMENT_DATE',new_title)
    date_only_change=old_title!=new_title
    if date_only_change:
        dates=[re.search(date_pattern,title)[0] for title in [old_title,new_title]]
        boxes=[page.search_for(date)[0] for page,date in zip([old[0],pdf[0]],dates)]
        box=boxes[0]|boxes[1];box+=(-2,-2,2,2);bounds=pdf[0].rect
        clips=[fitz.Rect(bounds.x0,bounds.y0,bounds.x1,box.y0),fitz.Rect(bounds.x0,box.y1,bounds.x1,bounds.y1),fitz.Rect(bounds.x0,box.y0,box.x0,box.y1),fitz.Rect(box.x1,box.y0,bounds.x1,box.y1)]
        for clip in clips:assert old[0].get_pixmap(clip=clip).samples==pdf[0].get_pixmap(clip=clip).samples
    changed_pages=[i+1 for i in range(len(pdf)) if i>=len(old) or pixel(pdf[i])!=pixel(old[i])]
    assert all(page==1 or page>=72 for page in changed_pages),changed_pages
    inspected=sorted({near for page in changed_pages for near in [page-1,page,page+1] if 1<=near<=len(pdf)})
    folder=Path('build/KGD-four-stage-mesh-paper-r1');images=[folder/f'page-{page}.png' for page in inspected]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for page,image in zip(inspected,images):pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(image)
        print(json.dumps(dict(pages=len(pdf),changed_pages=changed_pages,table_page=table_page,rendered_pages=[str(image) for image in images],title_page_date_only_change=date_only_change,figure_pages={row['figure']:row['page'] for row in figures})));return
    assert all(image.exists() for image in images)
    references=[i+1 for i,page in enumerate(pages) if page.startswith('References ')];assert len(references)==1 and all(row['page']<references[0] for row in figures)
    output=E/'KGD-four-stage-matched-mesh-r1-manuscript.json';snapshot=Path('.archive/KGD-four-stage-mesh-paper-snapshot-20261211-r1')
    assert not output.exists() and not snapshot.exists()
    old_snapshot=Path(prior['immutable_current_snapshot'])/'snapshot-manifest.json';old_files=checked(old_snapshot)['files'];reusable={str(Path(row['original']).resolve()):row for row in old_files}
    paths=list(dict.fromkeys([*map(Path,prior['bindings']),prior_path,preservation_path,Path(__file__),*receipts,*[Path(path) for report in reports for path in report['bindings']],Path('.agent-runtime/KGD-four-stage-mesh-paper-r1-build.log'),*images]))
    files=[]
    for path in paths:
        digest=sha(path);previous=reusable.get(str(path.resolve()))
        if previous and previous['sha256']==digest:target=Path(previous['archived']);assert sha(target)==digest
        elif path.resolve().is_relative_to(Path('.archive').resolve()):target=path
        else:
            target=snapshot/path.resolve().relative_to(Path.cwd());target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target);assert sha(target)==digest
        files.append(dict(original=str(path),archived=str(target),sha256=digest))
    snapshot.mkdir(parents=True,exist_ok=True);snapshot_manifest=snapshot/'snapshot-manifest.json'
    snapshot_manifest.write_text(json.dumps(dict(scope=__doc__,reused_immutable_snapshot=str(old_snapshot),files=files),indent=2)+'\n')
    result=dict(prior,scope=__doc__,passed=True,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),figure_count=len(figures),figures=figures,
        matched_mesh_stages=4,matched_mesh_table=dict(label='tab:kgd-matched-mesh-stages',number=table[1],page=table_page),
        title_page_only_date_changed=date_only_change,all_figure_artifact_bytes_unchanged=True,existing_equation_numbers_preserved=True,figures_1_to13_pages_pixel_identical=True,
        reference_list_first_page=references[0],all_figures_before_reference_list=True,rendered_pages_inspected=[str(image) for image in images],changed_pages=changed_pages,
        changed_predecessor_bindings=changed,previous_manifest=str(prior_path),previous_manifest_historical=True,predecessor_snapshot=str(predecessor),immutable_current_snapshot=str(snapshot),
        scientific_acceptance_pending=True,full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        bindings={str(path):sha(path) for path in [*paths,snapshot_manifest,snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,len(result['bindings']))
if __name__=='__main__':main()
