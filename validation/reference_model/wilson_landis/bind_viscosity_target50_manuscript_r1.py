"""Bind the qualified viscosity25/50 profiles and clipping-aware pressure endpoint."""
from pathlib import Path
import argparse,copy,hashlib,json,os,re,shutil
import fitz
from verify_kgd_bracket_prefix import checked,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--rendered-pages-inspected',action='store_true');args=parser.parse_args()
    E=Path('validation/evidence/reference-model');prior_path=E/'intrinsic-damage-layer-localization-r2-manuscript-r1.json';prior=json.loads(prior_path.read_text())
    predecessor=Path('.archive/viscosity-target50-paper-predecessor-20261211-r1');preservation=predecessor/'snapshot-manifest.json'
    for row in json.loads(preservation.read_text())['files']:assert sha(row['archived'])==row['sha256']
    assert sha(prior_path)==sha(predecessor/prior_path)
    allowed={'sections/kgd_onset_window_checks.tex',*['build/main.'+ext for ext in ['pdf','aux','log','fls']]};changed=[]
    for path,digest in prior['bindings'].items():
        if sha(path)!=digest:
            relative=str(Path(path).resolve().relative_to(Path.cwd().resolve()));assert relative in allowed,relative;changed.append(relative)
    case='KGD-viscosity-target50-accepted-prefix-r1'
    owner_path=E/'KGD-viscosity-target50-prefix-qualification-r1-owner-execution.json';owner=checked(owner_path)
    assert owner['passed'] and owner['qualified_saved_states']==129 and owner['native_checkpoint_counter']=='0128'
    assert owner['selected_target50_state']==127 and abs(owner['actual_target50_half_length']-49.8957049867475)<1e-12
    render_path=E/(owner['target_render']+'.json');render=checked(render_path);assert render['render_completed']
    profile_path=E/(owner['qualified_profiles']+'.json');profiles=checked(profile_path)
    assert [r['target_half_length'] for r in profiles['target_profiles'] if r['available']]==[25.,50.]
    pressure_path=E/'KGD-viscosity-pressure-statistics-through-target50-qualified-strokes-r1.json';pressure=checked(pressure_path)
    assert pressure['source_pressure']['source_axis_clipping_accounted'] and not pressure['source_pressure_startup_point_error_available']
    assert pressure['all_computed_pressure_and_volume_values_preserved'] and pressure['all_six_physical_checks_passed']
    assert pressure['source_pressure']['compared_saved_states']==121 and len(pressure['source_pressure']['excluded_saved_states'])==7
    p=pressure['source_pressure'];actual=p['actual'][-1];center=p['source_center'][-1];half=p['source_half_stroke'][-1]
    assert abs(actual-center)<half
    tex=Path('sections/kgd_onset_window_checks.tex').read_text()
    for value in [actual,center,center-half,center+half]:assert f'{value:.6f}' in tex,value
    assert f'{100*abs(actual/center-1):.4f}' in tex
    for measurement in render['measurements']:
        assert f"{measurement['actual_half_length']:.4f}" in tex
        for row in measurement['height_comparisons']:assert f"{100*row['relative_plotted_L2_difference']:.2f}" in tex
    assert '129' in tex and '2.11883776' in tex and '2.10385965' in tex
    new_paths=[owner_path,render_path,profile_path,pressure_path,preservation,Path(__file__),Path('.agent-runtime/viscosity-target50-paper-r1-build.log')]
    reports=[case,owner['native_readback'] if 'native_readback' in owner else case+'-end-native-readback-r1',
        case+'-constraint-audits-r3-execution',case+'-input-reduction-r1',case+'-native-materialization-r1',
        'KGD-viscosity-target50-upper-native-snapshot-r1','KGD-viscosity-target50-bracket-snapshot-r1',
        'KGD-viscosity-unclipped-pressure-through-target50-r1',owner['qualified_observables']]
    for name in reports:
        path=E/(name+'.json');report=checked(path);assert report.get('passed',True)
        new_paths += [path,*map(Path,report.get('bindings',{}))]
    suite=checked(E/(case+'-constraint-audits-r3-execution.json'));assert len(suite['stages'])==6 and suite['physical_tolerances_unchanged']
    for stage in suite['stages']:
        path=Path(stage['receipt']);report=checked(path);assert stage['exit_code']==0 and report['passed'];new_paths += [path,*map(Path,report['bindings'])]
    for report in [owner,render,profiles,pressure]:new_paths += list(map(Path,report['bindings']))
    pdf=fitz.open('build/main.pdf');before=fitz.open(predecessor/'build/main.pdf');aux=Path('build/main.aux').read_text();old_aux=(predecessor/'build/main.aux').read_text();texts=[page.get_text() for page in pdf];recorder=Path('build/main.fls').read_text()
    figures=[]
    for original in prior['figures']:
        row=copy.deepcopy(original)
        assert sha(row['artifact'])==row['sha256']
        if row['figure']==15:row.update(artifact=render['artifacts'][0],sha256=sha(render['artifacts'][0]),evidence=str(render_path),available_viscosity_targets=[25,50],viscosity_target75_available=False)
        match=re.search(r'\\newlabel\{'+re.escape(row['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux);assert match and int(match[1])==row['figure'];row['page']=int(match[2])
        assert row['artifact'] in recorder and re.search(r'Figure\s+'+str(row['figure'])+':',texts[row['page']-1]);figures.append(row)
    assert [row['figure'] for row in figures]==list(range(1,17))
    for label,number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',old_aux):assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
    refs=[i+1 for i,text in enumerate(texts) if re.match(r'^References(?:\s|$)',text)];assert len(refs)==1 and all(row['page']<refs[0] for row in figures)
    log=Path('build/main.log').read_text();assert not any(word in log for word in ['Undefined control sequence','Fatal error','Overfull']);assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
    pixel=lambda page:hashlib.sha256(page.get_pixmap().samples).hexdigest()
    changed_pages=[i+1 for i in range(len(pdf)) if i>=len(before) or pixel(before[i])!=pixel(pdf[i])]
    inspect=sorted({j for i in changed_pages for j in [i-1,i,i+1] if 1<=j<=len(pdf)})
    folder=Path('build/viscosity-target50-paper-r1');images=[folder/f'page-{i}.png' for i in inspect]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for number,image in zip(inspect,images):pdf[number-1].get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(image)
        print(json.dumps(dict(pages=len(pdf),changed_pages=changed_pages,inspection_pages=inspect,images=list(map(str,images))),indent=2));return
    assert all(image.exists() for image in images)
    output=E/'KGD-viscosity-target50-r1-manuscript.json';snapshot=Path('.archive/viscosity-target50-paper-snapshot-20261211-r1');assert not output.exists() and not snapshot.exists()
    paths=list(dict.fromkeys([*map(Path,prior['bindings']),prior_path,*new_paths,*images]));old_snapshot=Path(prior['immutable_current_snapshot']);archived=[]
    for path in paths:
        relative=path.resolve().relative_to(Path.cwd().resolve());target=snapshot/relative;target.parent.mkdir(parents=True,exist_ok=True);digest=sha(path);old=old_snapshot/relative
        if target.exists():assert sha(target)==digest
        elif old.is_file() and sha(old)==digest:os.link(old,target)
        else:shutil.copy2(path,target)
        assert sha(target)==digest;archived.append(dict(original=str(path),archived=str(target),sha256=digest))
    frozen_manifest=snapshot/'snapshot-manifest.json';frozen_manifest.write_text(json.dumps(dict(scope=__doc__,files=archived),indent=2)+'\n')
    result=copy.deepcopy(prior)
    result.update(scope=__doc__,passed=True,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),figures=figures,figure_count=16,
        replaced_live_figure_numbers=[15],all_figure_artifacts_unchanged=False,figure_artifacts_1_to14_and16_unchanged=True,
        all_live_figure_bindings_verified=True,all_figures_before_reference_list=True,reference_list_first_page=refs[0],existing_equation_numbers_preserved=True,
        viscosity_available_targets=[25,50],viscosity_target75_qualified=False,viscosity_native_saved_states=129,viscosity_native_counter='0128',
        viscosity_source_pressure_clipping_accounted=True,viscosity_startup_point_error_available=False,
        viscosity_last_unclipped_pressure=dict(volume=p['abscissa'][-1],actual=actual,source_midpoint=center,source_half_stroke=half,relative_midpoint_difference=actual/center-1),
        previous_manifest=str(prior_path),previous_manifest_historical=True,predecessor_snapshot=str(predecessor),immutable_current_snapshot=str(snapshot),
        rendered_pages_inspected=list(map(str,images)),changed_pages=changed_pages,changed_predecessor_bindings=changed,
        full_KGD_agreement_verified=False,full_mesh_time_convergence_verified=False,physical_opening_range_verified=False,scientific_acceptance_pending=True,
        bindings={str(path):sha(path) for path in [*paths,frozen_manifest,snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,len(result['bindings']),'bindings')


if __name__=='__main__':main()
