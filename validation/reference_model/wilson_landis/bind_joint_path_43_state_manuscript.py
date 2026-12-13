"""Bind the43-state joint limit and qualified KGD endpoints to the private manuscript."""
from pathlib import Path
import argparse,json,re,shutil,sys,hashlib
import fitz
from verify_kgd_bracket_prefix import checked,sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_intrinsic_pressure_input import read_parts


def reduction(case):
    E=Path('validation/evidence/reference-model');run_path=E/(case+'.json');r=checked(run_path)
    assert r['exit_code']==0 and r['all_ranks_library_verified']
    deck=Path(r['command'][r['command'].index('-i')+1]);parts=read_parts(deck.read_text())
    material=next(v for v in parts['Materials'].values() if v['type']=='ADReferenceDamageEnergy')
    assert 'gas_saturation' not in material and 'saturation_enrichment' not in material
    assert not any('satur' in n.lower() or n.lower()=='sg' for n in parts['Variables'])
    assert parts['Variables']['ux']['order']==parts['Variables']['uy']['order']=='SECOND'
    assert parts['Variables']['pw'].get('family','LAGRANGE')=='LAGRANGE'
    assert parts['Variables']['pw'].get('order','FIRST')=='FIRST'
    assert parts['Variables']['pressure_cell']['family']=='MONOMIAL' and parts['Variables']['pressure_cell']['order']=='CONSTANT'
    flows=[v for v in parts['Materials'].values() if v['type']=='ADFractureFluidBalance']
    assert len(flows)==1 and flows[0]['phase']=='w' and flows[0]['brinkman_shear']=='wilson_landis_flux_gradient'
    assert all(v['fluid_phases'].strip("'")=='w' for v in parts['Kernels'].values() if v['type']=='ADFractureMixtureMomentum')
    assert r['parameters']['beta_s']==r['parameters']['water_bulk']==0.
    code=Path(r['parameters']['app']).resolve().parent/'src/materials/ADReferenceDamageEnergy.C'
    text=code.read_text();assert 'addCoupledVar("gas_saturation", 0' in text and 'addCoupledVar("saturation_enrichment", 0' in text
    return dict(case=case,finite_reference_material=True,zero_damaged_grain_compliance=True,incompressible_water=True,gas_saturation_default_zero=True,saturation_gradient_and_jump_zero=True,entropy_saturation_diffusion_zero=True,one_water_momentum=True,EG_pressure=True,quadratic_displacement=True,published_flow_specialization_retained=True),[run_path,deck,code]


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--rendered-pages-inspected',action='store_true');args=parser.parse_args()
    E=Path('validation/evidence/reference-model');prior_path=E/'KGD-viscosity-first-target-r1-manuscript.json';prior=json.loads(prior_path.read_text())
    predecessor=Path('.archive/KGD-joint-path-through0p51002-paper-predecessor-20261210-r1');preserved=checked(predecessor/'snapshot-manifest.json')
    assert sha(prior_path)==sha(predecessor/prior_path)
    for row in preserved['files']:assert sha(row['archived'])==row['sha256']
    allowed={'sections/joint_undrained_benchmark_limit.tex','sections/kgd_onset_window_checks.tex',*['build/main.'+s for s in ['pdf','aux','log','fls']]};changed=[]
    for path,digest in prior['bindings'].items():
        if sha(path)!=digest:
            relative=str(Path(path).resolve().relative_to(Path.cwd().resolve()));assert relative in allowed,relative;changed.append(relative)
    reports=[E/(n+'.json') for n in ['KGD-eta0p005-matched-schedule-to0p51002-r1-owner-execution','KGD-eta0p01-vs0p005-growth-through0p51002-r1','KGD-eta0p01-vs0p005-observables-through0p51002-r1','KGD-joint-opening-path-published-pressure-through0p51002-r1','KGD-joint-opening-scale-paper-render-r1','KGD-qualified-manuscript-endpoints-r1','KGD-eta0p005-end-predictor-native-readback-r1']]
    owner,joint,observables,published,render,endpoints,native=[checked(p) for p in reports]
    assert owner['passed'] and owner['all_six_physical_audits_passed'] and len(joint['records'])==43
    assert joint['identical_mesh_and_matched_saved_times'] and not joint['states_or_fields_interpolated']
    assert native['exact_native_replay_verified'] and len(native['solution_field_differences'])==21
    assert render['rendered'] and endpoints['all_six_physical_checks_passed'] and endpoints['coarse_saved_states']==145
    tex=Path('sections/joint_undrained_benchmark_limit.tex').read_text();kgd=Path('sections/kgd_onset_window_checks.tex').read_text()
    fields=['displacement_increment','EG_pressure','relative_volume_flux','fluid_volume_increment','damage_increment']
    for t,label in [(1e-5,r'$10^{-5}$'),(2e-5,r'$2\times10^{-5}$'),(.01002,'$0.01002$'),(.05002,'$0.05002$'),(.07002,'$0.07002$'),(.13002,'$0.13002$'),(.15002,'$0.15002$'),(.31002,'$0.31002$'),(.51002,'$0.51002$')]:
        rows=[r for r in joint['records'] if abs(r['comparison_time']-t)<1e-12];assert len(rows)==1
        expected=label+' & '+' & '.join(f"{100*rows[0]['metrics'][k]['relative_L2_difference']:.4f}" for k in fields)+r'\\';assert expected in tex,expected
    for row in published['records']:
        p=row['endpoint'];assert f"{p['normalized_inlet_pressure']:.8f}" in tex and f"{100*p['relative_difference']:.2f}" in tex
    for value in ['0.11479529','0.00378005','All $43$ saved','fig:kgd-joint-opening-path']:assert value in tex,value
    for value in ['0.10002','seventeen saved states','$39$ updates',r'9.66\times10^{-13}','$144$',f"{endpoints['coarse_normalized_volume']:.8f}",f"{endpoints['coarse_normalized_pressure']:.8f}",f"{endpoints['published_pressure_center']:.8f}",f"{endpoints['published_line_half_width']:.8f}",f"{100*endpoints['relative_pressure_gap']:.2f}"]:assert value in kgd,value
    reductions=[];reduction_paths=[]
    for case in [joint['coarse_case'],joint['fine_case'],endpoints['coarse_case'],endpoints['fine_case']]:
        row,paths=reduction(case);reductions.append(row);reduction_paths+=paths
    for row in observables['records']:
        p=checked(E/(row['case']+'.json'))['parameters'];assert abs(p['Q_full_per_unit_height']*p['time_scale']/(p['opening_scale']*p['ell0']**2)-1)<1e-12
    # Existing reduced/prescribed and active transport families retain their verified artifacts.
    reductions_path=E/'both-phase-EV-reduced-figure-inputs-r1.json';old_reductions=json.loads(reductions_path.read_text());old_renders_path=E/'both-phase-EV-reduced-figure-renders-r1.json';old_renders=json.loads(old_renders_path.read_text());assert old_renders['passed']
    for row in old_reductions['figures'].values():
        for item in row['inputs']:assert sha(item['input'])==item['input_sha256']
    reduced_labels={r['label'] for r in old_renders['figure_placements']};assert len(reduced_labels)==9
    active={'fig:verification-core-flood':('Constrained unit-density core EG variant; distinct from fracture trace continuity','continuous-core-flood-r1-manuscript.json'),'fig:verification-capillary-matrix':('Active capillary two-phase transport; three-mesh entropy-viscosity cohort','two-phase-EV-matrix-stiff-figure-r1.json'),'fig:verification-finite-grain-capillary-matrix':('Active finite-grain capillary two-phase transport; three-mesh entropy-viscosity cohort','two-phase-EV-matrix-finite-figure-r1.json')}
    pdf=fitz.open('build/main.pdf');before=fitz.open(predecessor/'build/main.pdf');aux=Path('build/main.aux').read_text();old_aux=(predecessor/'build/main.aux').read_text();recorder=Path('build/main.fls').read_text();texts=[' '.join(page.get_text().split()) for page in pdf];figures=[]
    for old in prior['figures']:
        assert sha(old['artifact'])==old['sha256'];m=re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux);assert m
        expected=old['figure']+(1 if old['figure']>=13 else 0);assert int(m[1])==expected
        row=dict(old,figure=int(m[1]),page=int(m[2]));label=row['label']
        if label in reduced_labels:row.update(classification='Verified reduced/prescribed case; no independent saturation row or assembled saturation entropy diffusion',classification_evidence=str(reductions_path))
        elif label in active:row.update(classification=active[label][0],classification_evidence=str(E/active[label][1]))
        else:
            assert label in ['fig:kgd-first-target-profile','fig:kgd-viscosity-first-target'];row.update(classification='Audited single-water KGD reduction with published flow correction; identified reference-height traces')
        assert row['artifact'] in recorder and re.search(r'Figure\s+'+str(row['figure'])+':',texts[row['page']-1]);figures.append(row)
    artifact='build/reference-model/wilson-landis/KGD-joint-opening-scale-paper-through0p51002-r1.pdf';label='fig:kgd-joint-opening-path';m=re.search(r'\\newlabel\{'+label+r'\}\{\{(\d+)\}\{(\d+)\}',aux);assert m and int(m[1])==13 and artifact in recorder
    figures.append(dict(figure=13,label=label,page=int(m[2]),artifact=artifact,sha256=sha(artifact),classification='Freshly rendered43-state single-water joint-limit comparison; zero saturation diffusion',evidence=str(reports[4]),single_water_reduction_verified=True));figures.sort(key=lambda r:r['figure']);assert [r['figure'] for r in figures]==list(range(1,16))
    reference_pages=[i+1 for i,t in enumerate(texts) if t.startswith('References ')];assert len(reference_pages)==1 and all(r['page']<reference_pages[0] for r in figures)
    for label,number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',old_aux):assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
    log=Path('build/main.log').read_text();assert not any(t in log for t in ['Undefined control sequence','Fatal error','Overfull']);assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
    pixel=lambda p:hashlib.sha256(p.get_pixmap().samples).hexdigest()
    for old,new in zip(prior['figures'][:12],figures[:12]):assert pixel(before[old['page']-1])==pixel(pdf[new['page']-1]),old['label']
    changed_pages=[i+1 for i in range(len(pdf)) if i>=len(before) or pixel(pdf[i])!=pixel(before[i])];assert all(i>=63 for i in changed_pages),changed_pages
    inspected=sorted({j for i in changed_pages for j in [i-1,i,i+1] if 1<=j<=len(pdf)});folder=Path('build/KGD-joint-path-through0p51002-paper-r1');images=[folder/f'page-{p}.png' for p in inspected]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for p,img in zip(inspected,images):pdf[p-1].get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(img)
        print(json.dumps(dict(pages=len(pdf),changed_pages=changed_pages,figures=figures,rendered_pages=[str(p) for p in images])));return
    assert all(p.exists() for p in images)
    snapshot=Path('.archive/KGD-joint-path-through0p51002-paper-snapshot-20261210-r1');out=E/'KGD-joint-path-through0p51002-r1-manuscript.json';assert not snapshot.exists() and not out.exists()
    paths=[*map(Path,prior['bindings']),prior_path,predecessor/'snapshot-manifest.json',Path(__file__),*reports,*reduction_paths,reductions_path,old_renders_path,Path(artifact),Path('.agent-runtime/KGD-joint-path-through0p51002-paper-r1-build.log'),*images];copied=[]
    for path in dict.fromkeys(paths):
        target=snapshot/path.resolve().relative_to(Path.cwd().resolve());target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target);assert sha(path)==sha(target);copied.append(dict(original=str(path),archived=str(target),sha256=sha(path)))
    sm=snapshot/'snapshot-manifest.json';sm.write_text(json.dumps(dict(scope='Immutable manuscript/evidence snapshot; complete KGD and final scientific review outstanding',files=copied),indent=2)+'\n')
    result=dict(prior,scope=__doc__,passed=True,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),figure_count=15,figures=figures,distinct_figure_artifact_pdfs=len({r['artifact'] for r in figures}),all_live_figure_bindings_verified=True,existing_figure_artifact_bytes_unchanged=True,all_figure_artifact_bytes_unchanged=False,figures_1_to12_pages_pixel_identical=True,existing_equation_numbers_preserved=True,all_figures_before_reference_list=True,reference_list_first_page=reference_pages[0],qualified_joint_saved_states=43,qualified_fine_saved_states=17,fine_normalized_endpoint=.10002,fine_last_newton_updates=39,new_single_water_input_reductions=reductions,joint_table_values_verified_against_one_consistent_history=True,joint_opening_scale_comparison=str(reports[2]),joint_published_pressure_comparison=str(reports[3]),qualified_coarse_endpoint=str(reports[5]),rendered_pages_inspected=[str(p) for p in images],changed_pages=changed_pages,changed_predecessor_bindings=changed,previous_manifest=str(prior_path),previous_manifest_historical=True,predecessor_snapshot=str(predecessor),immutable_current_snapshot=str(snapshot),scientific_acceptance_pending=True,full_KGD_agreement_verified=False,physical_opening_range_verified=False,companion_site_status='Historical local-only original-project staging; no current manuscript or figure consumer',bindings={str(p):sha(p) for p in [*dict.fromkeys(paths),sm,snapshot/'build/main.pdf']})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out)


if __name__=='__main__':main()
