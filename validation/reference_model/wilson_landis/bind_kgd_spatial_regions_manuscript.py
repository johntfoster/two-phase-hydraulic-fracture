"""Bind the startup spatial-flux diagnostic to the canonical manuscript."""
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
    comparison_path = evidence/'KGD-startup-spatial-flux-regions-r1.json'
    comparison = checked(comparison_path)
    control_path = evidence/'KGD-startup-spatial-flux-regions-same-field-r1.json'
    control = checked(control_path)
    regions_path = evidence/'KGD-startup-nested-core-spatial-discrepancy-r1.json'
    regions = checked(regions_path)
    assert comparison['diagnostic_completed'] and comparison['actual_normalized_times'] == [.01002, .01002]
    assert comparison['original_flux_gate_unchanged'] and not comparison['KGD_validation_established']
    assert control['same_field_control'] and control['global_relative_flux_L2_difference'] == 0
    expected = {'inlet_error': '98.79', 'inlet_norm': '78.58', 'global': '62.61'}
    first = comparison['partition_by_reference_x'][0]
    assert round(100*first['fraction_of_squared_flux_error'], 2) == float(expected['inlet_error'])
    assert round(100*first['fraction_of_fine_squared_flux_norm'], 2) == float(expected['inlet_norm'])
    assert round(100*comparison['global_relative_flux_L2_difference'], 2) == float(expected['global'])
    for row, value in zip(comparison['sections'][:3], ['8.39','2.89','22.88']):
        assert round(100*row['relative_integrated_flux_difference'], 2) == float(value)
    prior_path = evidence/'KGD-first-load-limit-r1-manuscript.json'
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
    quantitative_pages = [i+1 for i, page in enumerate(text) if '98.79%' in page or '22.88%' in page]
    assert quantitative_pages
    quantitative = ' '.join(text[i-1] for i in quantitative_pages)
    for value in ['98.79%', '78.58%', '62.61%', '8.39%', '2.89%', '22.88%']:
        assert value in quantitative, value
    assert 'Physical opening-side identification' in quantitative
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
    render_dir = Path('build/KGD-startup-spatial-regions-paper-r1')
    pages = sorted(set([onset_page, *quantitative_pages, *viscosity_pages, figures[-1]['page']]))
    images = [render_dir/f'page-{page}.png' for page in pages]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=True)
        for page, image in zip(pages, images):
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
        print(json.dumps(dict(rendered_pages=[str(p) for p in images], final_binding_written=False)))
        return
    assert all(image.exists() for image in images)
    output = evidence/'KGD-startup-spatial-regions-r1-manuscript.json'
    assert not output.exists()
    snapshot = Path('.archive/KGD-startup-spatial-regions-paper-snapshot-20261209-r1')
    assert not snapshot.exists()
    sources = [Path('main.tex'), Path('defs.tex'), Path('all.bib'), *sorted(Path('sections').glob('*.tex'))]
    paths = [Path(__file__), Path(__file__).with_name('bind_kgd_viscosity_continuation_manuscript.py'),
        *sources, comparison_path, control_path, regions_path,
        *map(Path, comparison['bindings']), *map(Path, control['bindings']), *map(Path, regions['bindings']), prior_path,
        *[Path('build')/('main.'+suffix) for suffix in ['pdf', 'aux', 'log', 'fls']],
        Path('.agent-runtime/KGD-startup-spatial-regions-paper-r1-build.log'), predecessor_manifest,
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
        quantitative_text_pages=quantitative_pages,
        timestep_table_page=onset_page, viscosity_text_page=viscosity_pages[0],
        rendered_pages_inspected=[str(p) for p in images], quantitative_comparison=str(comparison_path), reader_control=str(control_path), regional_summary=str(regions_path),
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
