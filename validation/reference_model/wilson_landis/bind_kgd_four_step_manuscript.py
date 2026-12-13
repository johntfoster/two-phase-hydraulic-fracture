"""Bind the four-timestep onset comparison without promoting its failed flux gate."""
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
    summary_path = evidence/'KGD-onset-four-step-refinement-summary-r1.json'
    summary = checked(summary_path)
    assert summary['summary_completed'] and summary['original_acceptance_gates_unchanged']
    assert summary['all_pairs_have_only_endpoint_flux_accuracy_target_failing']
    assert not summary['endpoint_flux_accuracy_verified']
    assert [round(v, 2) for v in summary['integrated_flux_observed_successive_difference_slopes']] == [.98, .99]
    third = summary['records'][-1]
    assert third['comparison_steps'] == [.005, .0025]
    expected = {'displacement_increment': '0.0003906', 'pressure': '0.00002052',
                'relative_volume_flux': '4.6808'}
    for key, text in expected.items():
        precision = len(text.split('.')[1])
        assert round(100*third['metrics'][key]['relative_L2_difference'], precision) == float(text)
    assert round(100*third['scalars']['inlet_pressure']['relative_difference'], 8) == .00004035
    assert round(100*third['integrated_flux']['relative_reference_volume_L2_difference'], 2) == .93
    prior_path = evidence/'KGD-viscosity-through0p31002-r1-manuscript.json'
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
    match = re.search(r'\\newlabel\{tab:kgd-onset-time\}\{\{(\d+)\}\{(\d+)\}', aux)
    assert match
    table, table_page = int(match[1]), int(match[2])
    for value in [*expected.values(), '0.00004035', '0.005/0.0025']:
        assert value in text[table_page-1], value
    slope_pages = [i+1 for i, page in enumerate(text) if all(s in page for s in ['observed slopes', '0.98', '0.99'])]
    viscosity_pages = [i+1 for i, page in enumerate(text) if '0.40297' in page]
    assert len(slope_pages) == len(viscosity_pages) == 1
    limitation_pages = [i+1 for i, page in enumerate(text)
        if 'endpoint-flux target' in page and 'remain unverified' in page]
    assert len(limitation_pages) == 1 and abs(limitation_pages[0]-slope_pages[0]) <= 1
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
    render_dir = Path('build/KGD-onset-four-step-paper-r1')
    pages = sorted(set([table_page, *slope_pages, *limitation_pages, *viscosity_pages, figures[-1]['page']]))
    images = [render_dir/f'page-{page}.png' for page in pages]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=True)
        for page, image in zip(pages, images):
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
        print(json.dumps(dict(rendered_pages=[str(p) for p in images], final_binding_written=False)))
        return
    assert all(image.exists() for image in images)
    output = evidence/'KGD-onset-four-step-r1-manuscript.json'
    assert not output.exists()
    snapshot = Path('.archive/KGD-onset-four-step-paper-snapshot-20261209-r1')
    assert not snapshot.exists()
    sources = [Path('main.tex'), Path('defs.tex'), Path('all.bib'), *sorted(Path('sections').glob('*.tex'))]
    paths = [Path(__file__), Path(__file__).with_name('bind_kgd_viscosity_continuation_manuscript.py'),
        *sources, summary_path, *map(Path, summary['bindings']), prior_path,
        *[Path('build')/('main.'+suffix) for suffix in ['pdf', 'aux', 'log', 'fls']],
        Path('.agent-runtime/KGD-onset-four-step-paper-r1-build.log'),
        predecessor_manifest, *images, *[Path(f['artifact']) for f in figures]]
    copied = []
    root = Path.cwd().resolve()
    for source in dict.fromkeys(paths):
        destination = snapshot/source.resolve().relative_to(root)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        assert sha(source) == sha(destination)
        copied.append(dict(original=str(source), archived=str(destination), sha256=sha(source)))
    snapshot_manifest = snapshot/'snapshot-manifest.json'
    snapshot_manifest.write_text(json.dumps(dict(scope='Canonical source/PDF snapshot; no scientific review verdict', files=copied), indent=2)+'\n')
    result = dict(passed=True, scope=__doc__, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
        figure_count=len(figures), figures=figures, previous_figure_artifacts_unchanged=True,
        previous_figure_placements_unchanged=all(a['page'] == b['page'] for a, b in zip(prior['figures'], figures)),
        timestep_table=table, timestep_table_page=table_page,
        integrated_flux_text_page=slope_pages[0], viscosity_text_page=viscosity_pages[0],
        rendered_pages_inspected=[str(p) for p in images], quantitative_summary=str(summary_path),
        previous_manifest=str(prior_path), previous_manifest_historical=True,
        predecessor_generated_pdf_preserved=True, predecessor_snapshot=str(predecessor),
        immutable_current_snapshot=str(snapshot), full_KGD_agreement_verified=False,
        temporal_endpoint_flux_gate_passed=False, physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in [*paths, snapshot_manifest, snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
