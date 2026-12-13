"""Bind the coupled quadrature text while preserving every live figure."""
from pathlib import Path
import argparse,copy,hashlib,json,os,re,shutil
import fitz
from verify_kgd_bracket_prefix import checked,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected',action='store_true')
    args=parser.parse_args()
    E=Path('validation/evidence/reference-model')
    prior_path=E/'KGD-fine-target25-and-temporal-r1-manuscript.json'
    prior=json.loads(prior_path.read_text())
    predecessor=Path('.archive/KGD-coupled-quadrature-paper-predecessor-20261211-r1')
    preserved_path=predecessor/'snapshot-manifest.json'; preserved=json.loads(preserved_path.read_text())
    for row in preserved['files']:assert sha(row['archived'])==row['sha256']
    assert sha(prior_path)==sha(predecessor/prior_path)
    allowed={'sections/kgd_onset_window_checks.tex',*['build/main.'+s for s in ['pdf','aux','log','fls']]}
    changed=[]
    for path,digest in prior['bindings'].items():
        if sha(path)!=digest:
            relative=str(Path(path).resolve().relative_to(Path.cwd().resolve()))
            assert relative in allowed,relative
            changed.append(relative)
    reports=[E/(name+'.json') for name in [
        'KGD-coarse-coupled-quadrature-step-r1-comparison',
        'KGD-first-row-production-rule-coverage-r1',
        'KGD-coupled-quadrature-adapter-scope-r1',
        'KGD-coupled-quadrature-audits-r1-owner-execution',
        'KGD-coupled-quadrature-step-r4-owner-execution']]
    comparison,coverage,adapter,audits,execution=[checked(p) for p in reports]
    assert all(r['passed'] for r in [comparison,coverage,adapter,audits,execution])
    assert comparison['independent_six_checks_and_exact_native_replays_passed']
    assert not comparison['full_history_quadrature_convergence_verified']
    assert coverage['records'][0]['normal_compression_sample_count']==0
    assert coverage['records'][1]['cells_with_sampled_normal_compression']==37
    new_paths=list(reports)
    for record in comparison['records']:
        case=record['case']
        names=[case,case+'-input',case+'-field-assessment-r1',case+'-end-native-readback-r1',
            case+'-actual-rule-six-checks-r1',case+'-actual-rule-damage-r1',
            case+'-actual-rule-damage-history-r1',case+'-actual-rule-domain-r1',
            case+'-actual-rule-storage-r1',case+'-actual-rule-mass-work-r1',
            case+'-actual-rule-mass-work-r1-mass',case+'-actual-rule-mass-work-r1-raw-work',
            case+'-selected-initial-state-r1']
        for name in names:
            path=E/(name+'.json'); result=checked(path)
            if not name.endswith('-raw-work'):assert result.get('passed',True)
            new_paths += [path,*map(Path,result.get('bindings',{}))]
        new_paths.append(Path('build/reference-model/wilson-landis')/(case+'.e'))
    new_paths += [Path('agent_workflows/kgd-coupled-quadrature.md'),Path(__file__),
        *[Path('validation/reference_model/wilson_landis')/name for name in [
            'prepare_coupled_quadrature_step_r4.py','run_coupled_quadrature_step_r1.py',
            'audit_coupled_quadrature_step_r1.py','compare_coupled_quadrature_step_r1.py',
            'check_first_row_rule_coverage_r1.py']]]
    tex=Path('sections/kgd_onset_window_checks.tex').read_text()
    for token in ['88.7298','89.7938','0.14889115','0.14897307',r'$0.0550166\%$',
                  r'$0.0671346\%$',r'$0.1232\%$',r'$0.1084\%$',r'$0.0926\%$']:
        assert token in tex,token
    assert f"{100*comparison['relative_pressure_change']:.7f}"=='0.0550166'
    assert f"{-100*comparison['relative_half_damage_length_change']:.7f}"=='0.0671346'
    aux=Path('build/main.aux').read_text(); old_aux=(predecessor/'build/main.aux').read_text()
    pdf=fitz.open('build/main.pdf');before=fitz.open(predecessor/'build/main.pdf')
    texts=[p.get_text() for p in pdf];recorder=Path('build/main.fls').read_text();figures=[]
    for old in prior['figures']:
        row=copy.deepcopy(old)
        match=re.search(r'\\newlabel\{'+re.escape(row['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux)
        assert match and int(match[1])==row['figure']
        row['page']=int(match[2]);assert sha(row['artifact'])==row['sha256']
        assert row['artifact'] in recorder
        assert re.search(r'Figure\s+'+str(row['figure'])+':',texts[row['page']-1])
        figures.append(row)
    assert [r['figure'] for r in figures]==list(range(1,17))
    for label,number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',old_aux):
        assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
    references=[i+1 for i,t in enumerate(texts) if re.match(r'^References(?:\s|$)',t)]
    assert len(references)==1 and all(r['page']<references[0] for r in figures)
    log=Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence','Fatal error','Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
    pixel=lambda page:hashlib.sha256(page.get_pixmap().samples).hexdigest()
    for old,new in zip(prior['figures'][:13],figures[:13]):
        assert pixel(before[old['page']-1])==pixel(pdf[new['page']-1]),old['label']
    changed_pages=[i+1 for i in range(len(pdf)) if i>=len(before) or pixel(before[i])!=pixel(pdf[i])]
    inspection=sorted({j for i in changed_pages for j in [i-1,i,i+1] if 1<=j<=len(pdf)})
    folder=Path('build/KGD-coupled-quadrature-paper-r1');images=[folder/f'page-{i}.png' for i in inspection]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for number,path in zip(inspection,images):pdf[number-1].get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(path)
        print(json.dumps(dict(pages=len(pdf),changed_pages=changed_pages,inspection_pages=inspection,
            rendered_pages=[str(p) for p in images],figures=figures[-3:]),indent=2));return
    assert all(p.exists() for p in images)
    snapshot=Path('.archive/KGD-coupled-quadrature-paper-snapshot-20261211-r2')
    output=E/'KGD-coupled-quadrature-r1-manuscript.json';assert not snapshot.exists() and not output.exists()
    paths=[*map(Path,prior['bindings']),prior_path,preserved_path,*new_paths,
        Path('.agent-runtime/KGD-coupled-quadrature-paper-r1-build.log'),*images]
    paths=list(dict.fromkeys(paths));old_snapshot=Path(prior['immutable_current_snapshot']);archived=[]
    for path in paths:
        relative=path.resolve().relative_to(Path.cwd().resolve());target=snapshot/relative
        target.parent.mkdir(parents=True,exist_ok=True);digest=sha(path);frozen=old_snapshot/relative
        link_source=None
        if target.exists():
            # Absolute and relative receipt paths may name the same file.
            # Preserve both binding keys and one verified archive copy.
            assert sha(target)==digest
        elif frozen.is_file() and sha(frozen)==digest:
            os.link(frozen,target);link_source=str(frozen)
        else:shutil.copy2(path,target)
        assert sha(target)==digest
        archived.append(dict(original=str(path),archived=str(target),sha256=digest,immutable_predecessor_link_source=link_source))
    frozen_manifest=snapshot/'snapshot-manifest.json'
    frozen_manifest.write_text(json.dumps(dict(scope=__doc__,files=archived),indent=2)+'\n')
    result=copy.deepcopy(prior)
    result.update(scope=__doc__,passed=True,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),
        figures=figures,figure_count=16,all_live_figure_bindings_verified=True,all_figures_before_reference_list=True,
        reference_list_first_page=references[0],replaced_live_figure_numbers=[],all_figure_artifacts_unchanged=True,
        figures_1_to13_pages_pixel_identical=True,existing_equation_numbers_preserved=True,
        coupled_actual_rule_comparison_integrated=True,coupled_actual_rule_six_physical_checks_passed=True,
        coupled_relative_pressure_change=comparison['relative_pressure_change'],
        full_history_quadrature_convergence_verified=False,cause_of_published_pressure_gap_established=False,
        previous_manifest=str(prior_path),previous_manifest_historical=True,predecessor_snapshot=str(predecessor),
        immutable_current_snapshot=str(snapshot),rendered_pages_inspected=[str(p) for p in images],
        changed_pages=changed_pages,changed_predecessor_bindings=changed,
        bindings={str(p):sha(p) for p in [*paths,frozen_manifest,snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,flush=True)


if __name__=='__main__':
    main()
