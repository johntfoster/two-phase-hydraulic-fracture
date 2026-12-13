"""Bind qualified mesh/core-extent results and unchanged figure artifacts."""
from pathlib import Path
import argparse
import json
import re
import shutil

import fitz
from bind_kgd_viscosity_continuation_manuscript import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected', action='store_true')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    prior_path = evidence/'KGD-mesh-extent-verification-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-completed-core-extent-paper-predecessor-20261209-r1')
    preserved = json.loads((predecessor/'snapshot-manifest.json').read_text())
    for row in preserved['files']:
        assert sha(row['archived']) == row['sha256']
    assert sha(predecessor/prior_path) == sha(prior_path)
    allowed = {'sections/kgd_onset_window_checks.tex',
               *['build/main.'+s for s in ['pdf','aux','log','fls']]}
    changed = []
    for path, digest in prior['bindings'].items():
        if sha(path) != digest:
            relative = str(Path(path).resolve().relative_to(Path.cwd().resolve()))
            assert relative in allowed, relative
            changed.append(relative)
    dependencies = [evidence/(n+'.json') for n in [
        'KGD-target25-core40-h0p5-sequence-step42-r1-core120-vs40-all-saved-stages-r1',
        'KGD-fine-core40-matched-step05-r2-fine-core120-vs40-all-saved-stages-r1',
        'KGD-spatial-core40-h0p5-matched-step05-r1-h0p5-vs0p2-matched-history-r1',
        'KGD-spatial-matched-step05-flux-localization-r1']]
    coarse, fine, mesh, localization = [checked(p) for p in dependencies]
    assert all(d['diagnostic_completed'] for d in [coarse,fine,mesh,localization])
    proof_path = Path('provenance/KGD-core-extent-complete-20261209-r1.json')
    proof = checked(proof_path)
    assert proof['all_bound_source_hashes_verified']
    assert len(coarse['records']) == 43 and len(fine['records']) == len(mesh['records']) == 6
    assert proof['compared_saved_states'] == 43
    source = Path('sections/kgd_onset_window_checks.tex')
    tex = source.read_text()
    for row in mesh['records'][1:]:
        metrics = row['metrics']
        expected = (f"${row['actual_normalized_times'][0]:.5f}$ & "
            f"${100*metrics['displacement_increment']['relative_L2_difference']:.3f}$ & "
            f"${100*metrics['pressure']['relative_L2_difference']:.3f}$ & "
            f"${100*metrics['relative_volume_flux']['relative_L2_difference']:.3f}$" + r'\\')
        assert expected in tex, expected
    values = [coarse['records'][-1]['metrics'][k]['relative_L2_difference']
              for k in ['displacement_increment','pressure','relative_volume_flux','damage']]
    values += [max(r['metrics'][k]['relative_L2_difference'] or 0 for r in fine['records'])
               for k in ['relative_volume_flux','displacement_increment']]
    values += [abs(proof['target25']['signed_contour_difference'])]
    for value in values:
        mantissa, exponent = f'{value:.2e}'.split('e')
        assert mantissa+r'\times10^{'+str(int(exponent))+'}' in tex
    assert 'All $43$ saved states' in tex and 'All six saved states' in tex
    assert 'The target-$25$ extent check and' not in tex
    assert 'later, longer' in tex and 'remains unverified' in tex
    assert '26880' in tex and '9280' in tex
    pdf = fitz.open('build/main.pdf')
    texts = [' '.join(page.get_text().split()) for page in pdf]
    aux = Path('build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        match = re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux)
        assert match and int(match[1]) == old['figure']
        row = dict(old, page=int(match[2]))
        assert re.search(r'Figure\s+'+str(row['figure'])+':',texts[row['page']-1])
        assert row['artifact'] in recorder
        figures.append(row)
    assert len(figures) == 13 and len({r['artifact'] for r in figures}) == 12
    reference_pages = [i+1 for i,page in enumerate(pdf) if any(line.strip() == 'References' for line in page.get_text().splitlines())]
    assert len(reference_pages) == 1 and max(r['page'] for r in figures) < reference_pages[0]
    before_pdf = fitz.open(predecessor/'build/main.pdf')
    unchanged_pages = sorted({r['page'] for r in figures[:12]})
    for page in unchanged_pages:
        assert sha_bytes(pdf[page-1].get_pixmap().samples) == sha_bytes(before_pdf[page-1].get_pixmap().samples)
    # Adding a table must not renumber an existing equation.
    before_aux = (predecessor/'build/main.aux').read_text()
    for label, number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',before_aux):
        assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence','Fatal error','Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
    pages = sorted({i+1 for i,text in enumerate(texts)
        if any(token in text for token in ['26880','66.343','1.26210618'])} | {figures[-1]['page']})
    assert pages
    # Inspect the whole changed tail, including floated captions and final text.
    pages = list(range(max(1,min(pages)-1),len(pdf)+1))
    render_dir = Path('build/KGD-completed-core-extent-paper-r1')
    images = [render_dir/f'page-{p}.png' for p in pages]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=False)
        for page,image in zip(pages,images):
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(image)
        print(json.dumps(dict(pages=len(pdf),rendered_pages=[str(p) for p in images],final_binding_written=False)))
        return
    assert all(p.exists() for p in images)
    output = evidence/'KGD-completed-core-extent-r1-manuscript.json'
    snapshot = Path('.archive/KGD-completed-core-extent-paper-snapshot-20261209-r1')
    assert not output.exists() and not snapshot.exists()
    paths = [*map(Path,prior['bindings']),prior_path,predecessor/'snapshot-manifest.json',
        *dependencies,proof_path,Path(__file__),
        Path('.agent-runtime/KGD-completed-core-extent-paper-r1-build.log'),*images]
    copied = []
    for path in dict.fromkeys(paths):
        target = snapshot/path.resolve().relative_to(Path.cwd().resolve())
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,target)
        assert sha(path) == sha(target)
        copied.append(dict(original=str(path),archived=str(target),sha256=sha(path)))
    manifest = snapshot/'snapshot-manifest.json'
    manifest.write_text(json.dumps(dict(scope='Canonical source/PDF snapshot; no review verdict',files=copied),indent=2)+'\n')
    result = dict(passed=True,scope=__doc__,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),
        figure_count=13,figures=figures,distinct_figure_artifact_pdfs=12,
        all_live_figure_bindings_verified=True,all_figure_artifact_bytes_unchanged=True,
        figures_1_to12_pages_pixel_identical=True,existing_equation_numbers_preserved=True,
        all_figures_before_reference_list=True,reference_list_first_page=reference_pages[0],
        mesh_table_values_verified_against_qualified_fields=True,
        available_target_lengths=prior['available_target_lengths'],missing_target_lengths=prior['missing_target_lengths'],
        single_water_KGD_input_reduction=prior['single_water_KGD_input_reduction'],
        rendered_pages_inspected=[str(p) for p in images],previous_manifest=str(prior_path),
        previous_manifest_historical=True,predecessor_snapshot=str(predecessor),
        immutable_current_snapshot=str(snapshot),changed_predecessor_bindings=changed,
        temporal_flux_gate_passed=False,spatial_convergence_verified=False,
        full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in [*paths,manifest,snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output)


def sha_bytes(value):
    import hashlib
    return hashlib.sha256(value).hexdigest()


if __name__ == '__main__':
    main()
