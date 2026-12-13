"""Bind the audited viscosity KGD continuation and its first attained profile."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import sys
import fitz

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_kgd_bracket_prefix import checked,sha
from verify_intrinsic_pressure_input import read_parts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected',action='store_true')
    args=parser.parse_args()
    E=Path('validation/evidence/reference-model')
    prior_path=E/'KGD-fine-through0p09002-r1-manuscript.json'
    prior=json.loads(prior_path.read_text())
    predecessor=Path('.archive/KGD-viscosity-first-target-paper-predecessor-20261210-r1')
    predecessor_manifest=predecessor/'snapshot-manifest.json'
    for row in checked(predecessor_manifest)['files']:
        assert sha(row['archived'])==row['sha256']
    assert sha(prior_path)==sha(predecessor/prior_path)
    allowed={'sections/kgd_onset_window_checks.tex',*['build/main.'+s for s in ['pdf','aux','log','fls']]}
    changed=[]
    for path,digest in prior['bindings'].items():
        if sha(path)!=digest:
            relative=str(Path(path).resolve().relative_to(Path.cwd().resolve()))
            assert relative in allowed,relative
            changed.append(relative)
    source=Path('sections/kgd_onset_window_checks.tex');tex=source.read_text()
    for token in ['75','74','0.23679','0.23481','0.22697','0.24266','0.84',
                  '25.1759','0.703','0.69504189','10.88','9.98','10.06',
                  'fig:kgd-viscosity-first-target']:
        assert token in tex,token
    case='KGD-low-storage-viscosity-profile-t1p31002-r1'
    reports=[E/(case+s+'.json') for s in ['', '-constraint-audits-r1-execution',
        '-regime-qualified-profiles-r1','-regime-observables-r1',
        '-regime-labeled-progress-r1','-target-profile-comparison-r1','-inspected-target25-r1']]
    run,audits,profiles,observables,progress,target,inspection=[checked(p) for p in reports]
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and len(run['history'])==75
    assert audits['passed'] and audits['damage_constraint_work_accounted'] and audits['physical_tolerances_unchanged']
    for row in audits['stages']:
        assert row['exit_code']==0 and checked(row['receipt'])['passed']
    constraint=checked(next(row['receipt'] for row in audits['stages'] if row['label']=='work'))
    assert constraint['relative_work_gate']==2e-6 and constraint['all_noninitial_saved_states_audited']
    assert checked(audits['original_short_run_work'])['passed']==audits['original_short_run_work_passed']
    assert observables['all_six_physical_checks_passed']
    assert abs(observables['comparison_injected_volume'][-1]-1.31002)<1e-12
    actual=observables['inlet_pressure_over_sigma0'][-1]
    pressure=observables['source_pressure'];centre=pressure['source_center'][-1];width=pressure['source_half_stroke'][-1]
    assert f'{actual:.5f}'=='0.23679' and f'{centre:.5f}'=='0.23481'
    assert f'{centre-width:.5f}'=='0.22697' and f'{centre+width:.5f}'=='0.24266'
    assert centre-width<actual<centre+width and f'{100*(actual-centre)/centre:.2f}'=='0.84'
    assert target['available_target_lengths']==[25.] and target['unavailable_target_lengths']==[50.,75.]
    measurement=target['measurements'][0]
    assert measurement['target_half_length']==25. and f"{measurement['actual_half_length']:.4f}"=='25.1759'
    assert f"{100*measurement['length_mismatch']/25:.3f}"=='0.703'
    assert f"{measurement['comparison_time']:.8f}"=='0.69504189'
    assert [f"{100*r['relative_plotted_L2_difference']:.2f}" for r in measurement['height_comparisons']]==['10.88','9.98','10.06']
    assert all(not r['saved_states_interpolated'] for r in measurement['height_comparisons'])
    assert not target['physical_crack_surfaces_identified'] and not target['source_sampling_height_explicit']
    assert inspection['passed'] and inspection['all_six_physical_checks_passed']
    command=run['command'];deck=Path(command[command.index('-i')+1]);parts=read_parts(deck.read_text())
    material=next(v for v in parts['Materials'].values() if v['type']=='ADReferenceDamageEnergy')
    assert 'gas_saturation' not in material and 'saturation_enrichment' not in material
    assert not any('satur' in n.lower() or n.lower()=='sg' for n in parts['Variables'])
    assert parts['Variables']['ux']['order']==parts['Variables']['uy']['order']=='SECOND'
    assert parts['Variables']['pw'].get('family','LAGRANGE')=='LAGRANGE'
    assert parts['Variables']['pw'].get('order','FIRST')=='FIRST'
    assert parts['Variables']['pressure_cell']['family']=='MONOMIAL'
    assert parts['Variables']['pressure_cell']['order']=='CONSTANT'
    flows=[v for v in parts['Materials'].values() if v['type']=='ADFractureFluidBalance']
    assert len(flows)==1 and flows[0]['phase']=='w' and flows[0]['brinkman_shear']=='wilson_landis_flux_gradient'
    assert all(v['fluid_phases'].strip("'")=='w' for v in parts['Kernels'].values() if v['type']=='ADFractureMixtureMomentum')
    assert run['parameters']['beta_s']==run['parameters']['water_bulk']==0.
    assert run['parameters']['apparent_viscosity_geometry']=='source_Q1_vertex_reconstruction'
    app=Path(run['parameters']['app']).resolve()
    material_source=app.parent/'src/materials/ADReferenceDamageEnergy.C';code=material_source.read_text()
    assert 'addCoupledVar("gas_saturation", 0' in code and 'addCoupledVar("saturation_enrichment", 0' in code
    reduction=dict(finite_reference_material=True,zero_damaged_grain_compliance=True,
        incompressible_water=True,gas_saturation_default_zero=True,saturation_gradient_and_jump_zero=True,
        entropy_saturation_diffusion_zero=True,one_water_momentum=True,EG_pressure=True,
        quadratic_displacement=True,published_flow_specialization_retained=True)
    pdf=fitz.open('build/main.pdf');before=fitz.open(predecessor/'build/main.pdf')
    aux=Path('build/main.aux').read_text();old_aux=(predecessor/'build/main.aux').read_text()
    recorder=Path('build/main.fls').read_text();texts=[' '.join(p.get_text().split()) for p in pdf]
    figures=[]
    for old in prior['figures']:
        assert sha(old['artifact'])==old['sha256']
        match=re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux)
        assert match and int(match[1])==old['figure']
        row=dict(old,page=int(match[2]));figures.append(row)
        assert re.search(r'Figure\s+'+str(row['figure'])+':',texts[row['page']-1])
        assert row['artifact'] in recorder
    label='fig:kgd-viscosity-first-target'
    match=re.search(r'\\newlabel\{'+label+r'\}\{\{(\d+)\}\{(\d+)\}',aux)
    assert match and int(match[1])==14
    artifact=target['artifacts'][0];assert artifact.endswith('.pdf') and artifact in recorder
    figure=dict(figure=14,label=label,page=int(match[2]),artifact=artifact,sha256=sha(artifact),
        classification='Freshly rendered audited single-water reduction; viscosity target25 only',
        evidence=str(reports[5]),single_water_reduction_verified=True)
    assert 'Figure 14:' in texts[figure['page']-1]
    figures.append(figure)
    reference_pages=[i+1 for i,t in enumerate(texts) if t.startswith('References ')]
    assert len(reference_pages)==1 and all(r['page']<reference_pages[0] for r in figures)
    for label,number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',old_aux):
        assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
    log=Path('build/main.log').read_text()
    assert not any(v in log for v in ['Undefined control sequence','Fatal error','Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
    pixels=lambda page:hashlib.sha256(page.get_pixmap().samples).hexdigest()
    for old,new in zip(prior['figures'][:12],figures[:12]):
        assert pixels(before[old['page']-1])==pixels(pdf[new['page']-1])
    changed_pages=[i+1 for i in range(len(pdf)) if i>=len(before) or pixels(pdf[i])!=pixels(before[i])]
    assert all(p>42 for p in changed_pages)
    inspected=sorted({q for p in changed_pages for q in [p-1,p,p+1] if 1<=q<=len(pdf)})
    render=Path('build/KGD-viscosity-first-target-paper-r1')
    images=[render/('page-'+str(p)+'.png') for p in inspected]
    if not args.rendered_pages_inspected:
        render.mkdir(exist_ok=False)
        for p,img in zip(inspected,images):pdf[p-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(img)
        print(json.dumps(dict(pages=len(pdf),changed_pages=changed_pages,rendered_pages=[str(p) for p in images])))
        return
    assert all(p.exists() for p in images)
    output=E/'KGD-viscosity-first-target-r1-manuscript.json';snapshot=Path('.archive/KGD-viscosity-first-target-paper-snapshot-20261210-r1')
    assert not output.exists() and not snapshot.exists()
    paths=[*map(Path,prior['bindings']),prior_path,predecessor_manifest,Path(__file__),deck,material_source,
           *reports,Path(artifact),Path('.agent-runtime/KGD-viscosity-first-target-paper-r1-build.log'),*images]
    copied=[]
    for p in dict.fromkeys(paths):
        target_path=snapshot/p.resolve().relative_to(Path.cwd().resolve())
        target_path.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target_path)
        assert sha(p)==sha(target_path)
        copied.append(dict(original=str(p),archived=str(target_path),sha256=sha(p)))
    snapshot_manifest=snapshot/'snapshot-manifest.json'
    snapshot_manifest.write_text(json.dumps(dict(scope='Immutable current manuscript/evidence snapshot; final scientific review outstanding',files=copied),indent=2)+'\n')
    result=dict(prior,scope=__doc__,passed=True,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),figures=figures,
        figure_count=14,distinct_figure_artifact_pdfs=len({r['artifact'] for r in figures}),
        reference_list_first_page=reference_pages[0],all_figures_before_reference_list=True,
        all_live_figure_bindings_verified=True,all_figure_artifact_bytes_unchanged=False,
        existing_figure_artifact_bytes_unchanged=True,previous_manifest=str(prior_path),previous_manifest_historical=True,
        predecessor_snapshot=str(predecessor),immutable_current_snapshot=str(snapshot),
        changed_predecessor_bindings=changed,changed_pages=changed_pages,
        existing_equation_numbers_preserved=True,figures_1_to12_pages_pixel_identical=True,
        rendered_pages_inspected=[str(p) for p in images],viscosity_saved_states=75,
        viscosity_normalized_endpoint=1.31002,viscosity_single_water_input_reduction=reduction,
        available_target_lengths_regime='toughness',
        target_profile_availability_by_regime=dict(toughness=[25.,50.],viscosity=[25.]),
        missing_profile_targets_by_regime=dict(toughness=[75.],viscosity=[50.,75.]),
        scientific_acceptance_pending=True,full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in [*dict.fromkeys(paths),snapshot_manifest,snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output)


if __name__=='__main__':
    main()
