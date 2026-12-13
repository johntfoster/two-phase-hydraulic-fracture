"""Bind held-field damage verification while preserving all figure artifacts."""
from pathlib import Path
import argparse,json,re,shutil,hashlib
import fitz
from verify_kgd_bracket_prefix import checked,sha


def sci(x,digits):
    m,e=format(x,'.'+str(digits)+'e').split('e')
    return m+r'\times10^{'+str(int(e))+'}'


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--rendered-pages-inspected',action='store_true');args=p.parse_args()
    E=Path('validation/evidence/reference-model');prior_path=E/'KGD-all-three-target-profiles-r2-manuscript.json'
    prior=json.loads(prior_path.read_text());predecessor=Path('.archive/KGD-held-field-paper-predecessor-20261210-r1')
    preserved=checked(predecessor/'snapshot-manifest.json')
    for row in preserved['files']:assert sha(row['archived'])==row['sha256']
    assert sha(prior_path)==sha(predecessor/prior_path)
    allowed={'sections/kgd_onset_window_checks.tex',*['build/main.'+s for s in ['pdf','aux','log','fls']]};changed=[]
    for path,h in prior['bindings'].items():
        if sha(path)!=h:
            name=str(Path(path).resolve().relative_to(Path.cwd()));assert name in allowed,name;changed.append(name)
    force_path=E/'KGD-held-field-damage-force-limit-r1.json';kin_path=E/'KGD-measured-small-strain-kinematics-r1.json'
    force,kin=checked(force_path),checked(kin_path);assert force['diagnostic_completed'] and kin['diagnostic_completed']
    assert not force['independent_compiled_material_probe'] and not force['coupled_pressure_error_bounded']
    source=Path('sections/kgd_onset_window_checks.tex').read_text();kin_by_case={r['case']:r for r in kin['records']}
    for row in force['records']:
        assert row['active_or_prescribed_reaction_nodes_included'] and row['quadrature_points_per_direction']==3
        assert format(100*row['Q1_weak_difference_over_limit_vector_norm'],'.6g') in source
        k=kin_by_case[row['case']];assert k['damaged_grain_compliance']==0
        assert sci(k['maximum_sampled_F_minus_I_frobenius'],5) in source
        assert row['independent_relaxed_potential_derivative_controls'][0]['samples']==32
    error=max(r['independent_relaxed_potential_derivative_controls'][0]['maximum_derivative_difference_over_force_scale'] for r in force['records'])
    assert sci(error,2) in source
    for text in ['not isolate strain refinement','including prescribed and active reaction nodes','no bound on the pressure error','rather than differences between coupled solutions']:
        assert text in ' '.join(source.split()),text
    pdf=fitz.open('build/main.pdf');before=fitz.open(predecessor/'build/main.pdf');aux=Path('build/main.aux').read_text();old_aux=(predecessor/'build/main.aux').read_text();fls=Path('build/main.fls').read_text();texts=[' '.join(p.get_text().split()) for p in pdf]
    figures=[]
    for old in prior['figures']:
        assert sha(old['artifact'])==old['sha256'];m=re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux);assert m and int(m[1])==old['figure']
        row=dict(old,page=int(m[2]));assert row['artifact'] in fls and re.search(r'Figure\s+'+str(row['figure'])+':',texts[row['page']-1]);figures.append(row)
    assert len(figures)==15
    for label,number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',old_aux):assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
    references=[i+1 for i,t in enumerate(texts) if t.startswith('References ')];assert len(references)==1 and all(r['page']<references[0] for r in figures)
    log=Path('build/main.log').read_text();assert not any(t in log for t in ['Undefined control sequence','Fatal error','Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
    pixel=lambda p:hashlib.sha256(p.get_pixmap().samples).hexdigest()
    for a,b in zip(prior['figures'][:13],figures[:13]):assert pixel(before[a['page']-1])==pixel(pdf[b['page']-1]),a['label']
    changed_pages=[i+1 for i in range(len(pdf)) if i>=len(before) or pixel(pdf[i])!=pixel(before[i])];assert all(i>=71 for i in changed_pages),changed_pages
    inspected=sorted({j for i in changed_pages for j in [i-1,i,i+1] if 1<=j<=len(pdf)})
    folder=Path('build/KGD-held-field-paper-r1');images=[folder/f'page-{n}.png' for n in inspected]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for n,img in zip(inspected,images):pdf[n-1].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(img)
        print(json.dumps(dict(pages=len(pdf),changed_pages=changed_pages,rendered_pages=[str(p) for p in images],figure_pages={r['figure']:r['page'] for r in figures})));return
    assert all(p.exists() for p in images)
    out=E/'KGD-held-field-damage-verification-r2-manuscript.json';snapshot=Path('.archive/KGD-held-field-paper-snapshot-20261210-r2');assert not out.exists() and not snapshot.exists()
    paths=list(dict.fromkeys([*map(Path,prior['bindings']),prior_path,predecessor/'snapshot-manifest.json',Path(__file__),force_path,kin_path,E/'KGD-held-field-manifest-metadata-correction-r1.json',E/'KGD-held-field-damage-verification-r1-manuscript.json',*map(Path,force['bindings']),*map(Path,kin['bindings']),Path('.agent-runtime/KGD-held-field-paper-r1-build.log'),*images]))
    copied=[]
    for p in paths:
        target=snapshot/p.resolve().relative_to(Path.cwd());target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target);assert sha(target)==sha(p);copied.append(dict(original=str(p),archived=str(target),sha256=sha(p)))
    manifest=snapshot/'snapshot-manifest.json';manifest.write_text(json.dumps(dict(scope=__doc__,files=copied),indent=2)+'\n')
    result=dict(prior,scope=__doc__,passed=True,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),figures=figures,figure_count=15,
        all_figure_artifact_bytes_unchanged=True,existing_figure_artifact_bytes_unchanged=True,only_figure14_artifact_replaced=False,all_live_figure_bindings_verified=True,figures_1_to13_pages_pixel_identical=True,
        existing_equation_numbers_preserved=True,reference_list_first_page=references[0],all_figures_before_reference_list=True,
        held_field_damage_force_evidence=str(force_path),measured_kinematics_evidence=str(kin_path),
        held_field_check_is_not_coupled_solution_convergence=True,pressure_error_bound_established=False,
        rendered_pages_inspected=[str(p) for p in images],changed_pages=changed_pages,
        changed_predecessor_bindings=changed,nonpromoted_metadata_predecessor=str(E/'KGD-held-field-damage-verification-r1-manuscript.json'),previous_manifest=str(prior_path),previous_manifest_historical=True,predecessor_snapshot=str(predecessor),immutable_current_snapshot=str(snapshot),
        scientific_acceptance_pending=True,full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in [*paths,manifest,snapshot/'build/main.pdf']})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,len(result['bindings']))


if __name__=='__main__':main()
