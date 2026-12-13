"""Bind the corrected KGD material length and verified source conventions."""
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
    comparison_path = evidence/'KGD-source-inlet-and-length-conventions-r1.json'
    comparison = checked(comparison_path)
    assert comparison['passed'] and comparison['input_length_values_correct']
    assert comparison['source_point_injection_matches_stated_load_geometry']
    assert not comparison['physics_inputs_or_acceptance_gates_changed']
    assert all(row['ell0']==1 and row['ell_s']==2 for row in comparison['records'])
    source = Path('sections/kgd_onset_window_checks.tex').read_text()
    assert 'fixed benchmark length unit $\\ell_0=1$' in source
    assert 'material damage length is $\\ell_s=2\\ell_0$' in source
    assert '$\\ell_0=2$' not in source
    control_path = evidence/'KGD-startup-spatial-flux-regions-same-field-r1.json'
    control = checked(control_path)
    regions_path = evidence/'KGD-startup-nested-core-spatial-discrepancy-r1.json'
    regions = checked(regions_path)
    assert control['same_field_control'] and control['global_relative_flux_L2_difference']==0
    prior_path = evidence/'KGD-startup-spatial-regions-r1-manuscript.json'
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
    onset = re.search(r'\\newlabel\{sec:kgd-onset-window\}\{\{[^}]+\}\{(\d+)\}', aux)
    assert onset
    length_page=int(onset[1])
    assert 'fixed benchmark length unit' in text[length_page-1]
    assert 'material damage length' in text[length_page-1]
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
    render_dir = Path('build/KGD-length-convention-paper-r1')
    pages = sorted(set([length_page, onset_page, *quantitative_pages, *viscosity_pages, figures[-1]['page']]))
    images = [render_dir/f'page-{page}.png' for page in pages]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=True)
        for page, image in zip(pages, images):
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
        print(json.dumps(dict(rendered_pages=[str(p) for p in images], final_binding_written=False)))
        return
    assert all(image.exists() for image in images)
    output = evidence/'KGD-length-convention-r1-manuscript.json'
    assert not output.exists()
    snapshot = Path('.archive/KGD-length-convention-paper-snapshot-20261209-r1')
    assert not snapshot.exists()
    sources = [Path('main.tex'), Path('defs.tex'), Path('all.bib'), *sorted(Path('sections').glob('*.tex'))]
    paths = [Path(__file__), Path(__file__).with_name('bind_kgd_viscosity_continuation_manuscript.py'),
        *sources, Path('references/notes/wilson-landis-2016-hydraulic-fracture.md'), comparison_path, control_path, regions_path,
        *map(Path, comparison['bindings']), *map(Path, control['bindings']), *map(Path, regions['bindings']), prior_path,
        *[Path('build')/('main.'+suffix) for suffix in ['pdf', 'aux', 'log', 'fls']],
        Path('.agent-runtime/KGD-length-convention-paper-r1-build.log'), predecessor_manifest,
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
        rendered_pages_inspected=[str(p) for p in images], length_convention_text_page=length_page, source_and_length_conventions=str(comparison_path), reader_control=str(control_path), regional_summary=str(regions_path),
        previous_manifest=str(prior_path), previous_manifest_historical=True,
        predecessor_generated_pdf_preserved=True, predecessor_snapshot=str(predecessor),
        immutable_current_snapshot=str(snapshot), asymptotic_rate_established=False,
        full_KGD_agreement_verified=False, temporal_endpoint_flux_gate_passed=False,
        physical_opening_range_verified=False, source_inlet_type_verified=True, physics_inputs_changed=False,
        bindings={str(p):sha(p) for p in [*paths, snapshot_manifest, snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
