"""Bind the audited two-scale growth comparison to the canonical manuscript."""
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
    comparison_path = evidence/'KGD-eta0p01-vs0p005-fixed-growth-r1.json'
    comparison = checked(comparison_path)
    assert comparison['report_completed'] and comparison['identical_mesh_and_matched_saved_times']
    assert comparison['eta_coarse'] == .01 and comparison['eta_fine'] == .005
    assert not comparison['asymptotic_rate_established']
    final = comparison['records'][-1]
    assert abs(final['comparison_time']-.05002) < 1e-12
    expected = {'displacement_increment': '2.2622', 'EG_pressure': '0.0540',
        'relative_volume_flux': '0.2662', 'fluid_volume_increment': '0.1789', 'damage_increment': '0.3794'}
    for key, value in expected.items():
        assert round(100*final['metrics'][key]['relative_L2_difference'], 4) == float(value)
    assert f"{final['metrics']['damage_increment']['maximum_absolute_difference']:.2e}" == '2.28e-03'
    prior_path = evidence/'KGD-length-convention-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path(prior['immutable_current_snapshot'])
    predecessor_manifest = predecessor/'snapshot-manifest.json'
    preserved = json.loads(predecessor_manifest.read_text())
    archived = {}
    for row in preserved['files']:
        assert sha(row['archived']) == row['sha256'], row['archived']
        archived[row['original']] = row
    assert archived['build/main.pdf']['sha256'] == prior['manuscript_sha256']
    for source, digest in prior['bindings'].items():
        if source.startswith('sections/') or source in ['main.tex', 'defs.tex', 'all.bib']:
            assert archived[source]['sha256'] == digest, source

    pdf = fitz.open('build/main.pdf')
    aux = Path('build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    text = [' '.join(page.get_text().split()) for page in pdf]
    match = re.search(r'\\newlabel\{tab:joint-coupled-startup\}\{\{(\d+)\}\{(\d+)\}', aux)
    assert match
    table, table_page = int(match[1]), int(match[2])
    for value in [*expected.values(), '0.05002']:
        assert value in text[table_page-1], value
    quantitative_pages = [i+1 for i, page in enumerate(text) if '0.0540%' in page and '2.2622%' in page]
    assert len(quantitative_pages) == 1
    assert 'without an asymptotic rate' in ' '.join(text)
    match = re.search(r'\\newlabel\{tab:kgd-onset-time\}\{\{(\d+)\}\{(\d+)\}', aux)
    assert match
    onset_page = int(match[2])
    assert '4.6808' in text[onset_page-1]
    viscosity_pages = [i+1 for i, page in enumerate(text) if '0.40297' in page]
    assert len(viscosity_pages) == 1
    for value in ['3.22%', '8.85%']:
        assert value in text[viscosity_pages[0]-1]
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        match = re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == old['figure']
        page = int(match[2])
        assert re.search(r'Figure\s+'+str(old['figure'])+':', text[page-1])
        assert old['artifact'] in recorder
        figures.append(dict(old, page=page))
    assert len(figures) == 13
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    render_dir = Path('build/KGD-two-scale-growth-paper-r1')
    pages = sorted(set([table_page, onset_page, *quantitative_pages, *viscosity_pages, figures[-1]['page']]))
    images = [render_dir/f'page-{page}.png' for page in pages]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=True)
        for page, image in zip(pages, images):
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
        print(json.dumps(dict(rendered_pages=[str(p) for p in images], final_binding_written=False)))
        return
    assert all(image.exists() for image in images)
    output = evidence/'KGD-two-scale-growth-r1-manuscript.json'
    assert not output.exists()
    snapshot = Path('.archive/KGD-two-scale-growth-paper-snapshot-20261209-r1')
    assert not snapshot.exists()
    sources = [Path('main.tex'), Path('defs.tex'), Path('all.bib'), *sorted(Path('sections').glob('*.tex'))]
    paths = [Path(__file__), Path(__file__).with_name('bind_kgd_viscosity_continuation_manuscript.py'),
        *sources, evidence/'KGD-two-scale-growth-contour-summary-r1.json', comparison_path, *map(Path, comparison['bindings']), prior_path,
        *[Path('build')/('main.'+suffix) for suffix in ['pdf', 'aux', 'log', 'fls']],
        Path('.agent-runtime/KGD-two-scale-growth-paper-r1-build.log'), predecessor_manifest,
        *images, *[Path(f['artifact']) for f in figures]]
    copied = []
    root = Path.cwd().resolve()
    for source in dict.fromkeys(paths):
        destination = snapshot/source.resolve().relative_to(root)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        assert sha(source) == sha(destination)
        copied.append(dict(original=str(source), archived=str(destination), sha256=sha(source)))
    snapshot_manifest = snapshot/'snapshot-manifest.json'
    snapshot_manifest.write_text(json.dumps(dict(scope='Canonical source/PDF snapshot; no review verdict', files=copied), indent=2)+'\n')
    result = dict(passed=True, scope=__doc__, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
        figure_count=len(figures), figures=figures, previous_figure_artifacts_unchanged=True,
        previous_figure_placements_unchanged=all(a['page'] == b['page'] for a, b in zip(prior['figures'], figures)),
        two_scale_growth_table=table, two_scale_growth_table_page=table_page, quantitative_text_pages=quantitative_pages,
        timestep_table_page=onset_page, viscosity_text_page=viscosity_pages[0],
        rendered_pages_inspected=[str(p) for p in images], quantitative_comparison=str(comparison_path),
        previous_manifest=str(prior_path), previous_manifest_historical=True,
        predecessor_generated_pdf_preserved=True, predecessor_snapshot=str(predecessor),
        immutable_current_snapshot=str(snapshot), asymptotic_rate_established=False,
        full_KGD_agreement_verified=False, temporal_endpoint_flux_gate_passed=False,
        physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in [*paths, snapshot_manifest, snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
