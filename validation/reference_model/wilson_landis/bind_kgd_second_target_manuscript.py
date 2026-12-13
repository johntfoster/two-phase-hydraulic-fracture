"""Bind both attained KGD profiles and the unchanged twelve other figures."""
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
    prior_path = evidence / 'KGD-viscosity-through0p51002-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-second-target-paper-predecessor-20261209-r1')
    predecessor_manifest = predecessor / 'snapshot-manifest.json'
    old_files = json.loads(predecessor_manifest.read_text())['files']
    for row in old_files:
        assert sha(row['archived']) == row['sha256'], row['archived']
    assert sha(predecessor / prior_path) == sha(prior_path)
    assert sha(predecessor / 'build/main.pdf') == prior['manuscript_sha256']
    case = 'KGD-constraint-profile-range-mpi4-t1p31002-r3'
    dependencies = [evidence / (n + '.json') for n in [
        case + '-constraint-audits-r3-execution',
        case + '-constraint-qualified-profiles-r1',
        case + '-WL-figure7-target-profiles-r1',
        'KGD-target50-prefix-qualification-r1', 'KGD-target50-native-readback-r1']]
    summary, profiles, render, prefix, replay = [checked(p) for p in dependencies]
    assert summary['passed'] and len(summary['stages']) == 6
    assert render['render_completed'] and render['available_target_lengths'] == [25., 50.]
    assert render['unavailable_target_lengths'] == [75.]
    assert prefix['passed'] and prefix['all_archived_variables_and_masks_exact']
    assert replay['exact_native_replay_verified'] and replay['all_solution_fields_and_masks_exact']
    second = render['measurements'][1]
    assert second['selected_accepted_state'] == prefix['selected_state_index'] == 85
    assert abs(second['actual_half_length'] - 49.90790957609137) < 1e-12
    assert [round(100 * v['relative_plotted_L2_difference'], 2)
            for v in second['height_comparisons']] == [6.07, 6.51, 6.79]
    run_path = evidence / (case + '.json')
    run = checked(run_path)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert len(run['history']) == 89 and run['parameters']['beta_s'] == 0
    deck = Path(run['command'][run['command'].index('-i') + 1])
    assert 'gas_saturation' not in deck.read_text() and 'saturation_enrichment' not in deck.read_text()
    material = Path(run['parameters']['app']).parent / 'src/materials/ADReferenceDamageEnergy.C'
    assert 'addCoupledVar("gas_saturation", 0,' in material.read_text()
    assert 'addCoupledVar("saturation_enrichment", 0,' in material.read_text()
    pdf = fitz.open('build/main.pdf')
    texts = [' '.join(page.get_text().split()) for page in pdf]
    text_pages = [i + 1 for i, text in enumerate(texts) if '1.26210618' in text]
    assert len(text_pages) == 1
    for value in ['49.9079', '0.184%', '6.07%', '6.51%', '6.79%', '88 accepted']:
        assert value in texts[text_pages[0] - 1], value
    assert 'does not establish an opening error or mesh convergence' in texts[text_pages[0] - 1]
    aux = Path('build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        figure = dict(old)
        if old['figure'] == 13:
            figure.update(artifact=render['artifacts'][0], sha256=sha(render['artifacts'][0]))
        match = re.search(r'\\newlabel\{' + re.escape(figure['label']) +
                          r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == old['figure']
        figure['page'] = int(match[2])
        assert re.search(r'Figure\s+' + str(old['figure']) + ':', texts[figure['page'] - 1])
        assert figure['artifact'] in recorder
        figures.append(figure)
    assert len(figures) == 13
    assert len({f['artifact'] for f in figures}) == len({f['artifact'] for f in prior['figures']})
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    pages = sorted(set([*text_pages, figures[-1]['page']]))
    render_dir = Path('build/KGD-second-target-paper-r1')
    images = [render_dir / f'page-{p}.png' for p in pages]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=False)
        for page, image in zip(pages, images):
            pdf[page - 1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
        print(json.dumps(dict(rendered_pages=[str(p) for p in images], final_binding_written=False)))
        return
    assert all(p.exists() for p in images)
    output = evidence / 'KGD-second-target-profiles-r1-manuscript.json'
    snapshot = Path('.archive/KGD-second-target-paper-snapshot-20261209-r1')
    assert not output.exists() and not snapshot.exists()
    paths = [Path(__file__), Path('main.tex'), Path('defs.tex'), Path('all.bib'),
             *sorted(Path('sections').glob('*.tex')), *dependencies, run_path, deck, material,
             prior_path, predecessor_manifest, predecessor / prior_path,
             *[Path('build') / ('main.' + s) for s in ('pdf', 'aux', 'log', 'fls')],
             Path('.agent-runtime/KGD-second-target-paper-r1-build.log'),
             *images, *[Path(f['artifact']) for f in figures]]
    copied = []
    for source in dict.fromkeys(paths):
        destination = snapshot / source.resolve().relative_to(Path.cwd().resolve())
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        assert sha(source) == sha(destination)
        copied.append(dict(original=str(source), archived=str(destination), sha256=sha(source)))
    manifest = snapshot / 'snapshot-manifest.json'
    manifest.write_text(json.dumps(dict(scope='Canonical source/PDF snapshot; no review verdict',
                                       files=copied), indent=2) + '\n')
    result = dict(passed=True, scope=__doc__, pages=len(pdf),
        manuscript_sha256=sha('build/main.pdf'), figure_count=13, figures=figures,
        distinct_figure_artifact_pdfs=len({f['artifact'] for f in figures}),
        all_live_figure_bindings_verified=True, replaced_figure_numbers=[13],
        previous_figures_1_to12_unchanged=True,
        previous_figures_1_to12_placements_unchanged=all(
            a['page'] == b['page'] for a, b in zip(prior['figures'][:12], figures[:12])),
        available_target_lengths=[25., 50.], missing_target_lengths=[75.],
        target50_trace_relative_L2_differences=[v['relative_plotted_L2_difference']
                                             for v in second['height_comparisons']],
        target50_exact_native_replay_verified=True,
        single_water_input_reduction=dict(gas_saturation=0, water_saturation=1,
            saturation_gradients_and_jumps=0, entropy_saturation_diffusion_contribution=0,
            active_two_fluid_transport_verified=False),
        rendered_pages_inspected=[str(p) for p in images], previous_manifest=str(prior_path),
        previous_manifest_historical=True, predecessor_generated_pdf_preserved=True,
        predecessor_snapshot=str(predecessor), immutable_current_snapshot=str(snapshot),
        temporal_flux_gate_passed=False, spatial_convergence_verified=False,
        full_KGD_agreement_verified=False, physical_opening_range_verified=False,
        bindings={str(p): sha(p) for p in [*paths, manifest, snapshot / 'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
