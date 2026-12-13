"""Bind the longer audited viscosity history to the canonical manuscript.

Render the affected pages first. Final binding requires separate inspection
of those renders. Preserve every earlier snapshot and figure artifact.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import fitz


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    record = json.loads(Path(path).read_text())
    for source, digest in record.get('bindings', {}).items():
        assert sha(source) == digest, source
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected', action='store_true')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    prior_path = evidence/'KGD-unclipped-viscosity-pressure-r1-manuscript.json'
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

    comparison_path = evidence/'KGD-viscosity-unclipped-pressure-through0p31002-r1.json'
    comparison = checked(comparison_path)
    assert comparison['comparison_completed'] and comparison['all_six_physical_checks_passed']
    last = comparison['unclipped_saved_states'][-1]
    assert abs(last['volume']-.31002) < 1e-12
    assert round(last['computed_pressure_over_sigma0'], 5) == .40297
    assert round(last['source_upper'], 5) == .39041
    assert round(last['source_midpoint'], 5) == .37022
    assert round(100*last['relative_excess_above_upper_stroke'], 2) == 3.22
    assert round(100*last['relative_midpoint_difference'], 2) == 8.85
    summary_path = evidence/(comparison['case']+'-constraint-audits-r1-execution.json')
    summary = checked(summary_path)
    assert summary['passed']
    required = {'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
    assert {row['label'] for row in summary['stages']} == required
    gates = []
    for row in summary['stages']:
        gate = checked(row['receipt'])
        assert row['exit_code'] == 0 and gate['passed'] and gate['case'] == comparison['case']
        gates.append(Path(row['receipt']))

    pdf = fitz.open('build/main.pdf')
    aux = Path('build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        match = re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == old['figure']
        page = int(match[2])
        assert re.search(r'Figure\s+'+str(old['figure'])+':', pdf[page-1].get_text())
        assert old['artifact'] in recorder
        figures.append(dict(old, page=page))
    pages = [i+1 for i, page in enumerate(pdf) if '0.40297' in page.get_text()]
    assert len(pages) == 1
    text = ' '.join(pdf[pages[0]-1].get_text().split())
    for phrase in ['0.31002', '0.39041', '0.37022', '3.22%', '8.85%', '6.86%', '17.55%']:
        assert phrase in text, phrase
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    render_dir = Path('build/KGD-viscosity-through0p31002-paper-r1')
    images = [render_dir/f'page-{page}.png' for page in sorted(set(pages+[figures[-1]['page']]))]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=True)
        for image in images:
            page = int(image.stem.split('-')[-1])
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
        print(json.dumps(dict(rendered_pages=[str(p) for p in images], final_binding_written=False)))
        return
    assert all(image.exists() for image in images)
    output = evidence/'KGD-viscosity-through0p31002-r1-manuscript.json'
    assert not output.exists()
    snapshot = Path('.archive/KGD-viscosity-through0p31002-paper-snapshot-20261209-r1')
    assert not snapshot.exists()
    sources = [Path('main.tex'), Path('defs.tex'), Path('all.bib'), *sorted(Path('sections').glob('*.tex'))]
    paths = [Path(__file__), *sources, comparison_path, summary_path, *gates, prior_path,
        *[Path('build')/('main.'+suffix) for suffix in ['pdf', 'aux', 'log', 'fls']],
        Path('.agent-runtime/KGD-viscosity-through0p31002-paper-r1-build.log'),
        predecessor_manifest, *images, *[Path(f['artifact']) for f in figures]]
    copied = []
    root = Path.cwd().resolve()
    for source in dict.fromkeys(paths):
        relative = source.resolve().relative_to(root)
        destination = snapshot/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        assert sha(source) == sha(destination)
        copied.append(dict(original=str(source), archived=str(destination), sha256=sha(source)))
    snapshot_manifest = snapshot/'snapshot-manifest.json'
    snapshot_manifest.write_text(json.dumps(dict(scope='Canonical source and PDF snapshot; no review verdict', files=copied), indent=2)+'\n')
    result = dict(passed=True, scope=__doc__, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
        figure_count=len(figures), figures=figures, previous_figure_artifacts_unchanged=True,
        previous_figure_placements_unchanged=all(a['page'] == b['page'] for a, b in zip(prior['figures'], figures)),
        quantitative_text_page=pages[0], rendered_pages_inspected=[str(p) for p in images],
        standalone_comparison=str(comparison_path), previous_manifest=str(prior_path),
        previous_manifest_historical=True, predecessor_generated_pdf_preserved=True,
        predecessor_snapshot=str(predecessor), immutable_current_snapshot=str(snapshot),
        full_KGD_agreement_verified=False, temporal_flux_gate_passed=False,
        physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in [*paths, snapshot_manifest, snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
