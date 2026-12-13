"""Bind the later accepted viscosity pressure comparison to the manuscript."""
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
    comparison_path = evidence/'KGD-viscosity-unclipped-pressure-through0p51002-r1.json'
    comparison = checked(comparison_path)
    assert comparison['comparison_completed'] and comparison['all_six_physical_checks_passed']
    final = comparison['unclipped_saved_states'][-1]
    assert abs(final['volume']-.51002) < 1e-12
    assert round(100*final['relative_midpoint_difference'], 2) == 4.91
    assert round(100*final['relative_excess_above_upper_stroke'], 2) == .96
    prior_path = evidence/'KGD-two-scale-growth-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path(prior['immutable_current_snapshot'])
    predecessor_manifest = predecessor/'snapshot-manifest.json'
    previous_files = json.loads(predecessor_manifest.read_text())['files']
    for row in previous_files:
        assert sha(row['archived']) == row['sha256'], row['archived']
    archived = {r['original']:r for r in previous_files}
    assert archived['build/main.pdf']['sha256'] == prior['manuscript_sha256']
    pdf = fitz.open('build/main.pdf')
    texts = [' '.join(page.get_text().split()) for page in pdf]
    pages = [i+1 for i, text in enumerate(texts) if '0.33216' in text]
    assert len(pages) == 1
    for value in ['0.51002', '0.31662', '0.32900', '4.91%', '0.96%']:
        assert value in texts[pages[0]-1], value
    assert 'does not establish mesh or time convergence' in texts[pages[0]-1]
    aux = Path('build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        match = re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == old['figure']
        page = int(match[2])
        assert re.search(r'Figure\s+'+str(old['figure'])+':', texts[page-1])
        assert old['artifact'] in recorder
        figures.append(dict(old, page=page))
    assert len(figures) == 13
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    render_pages = sorted(set([*pages, min(pages[0]+1, len(pdf)), figures[-1]['page']]))
    render_dir = Path('build/KGD-viscosity-through0p51002-paper-r1')
    images = [render_dir/f'page-{page}.png' for page in render_pages]
    if not args.rendered_pages_inspected:
        render_dir.mkdir(exist_ok=True)
        for page, image in zip(render_pages, images):
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
        print(json.dumps(dict(rendered_pages=[str(p) for p in images], final_binding_written=False)))
        return
    assert all(image.exists() for image in images)
    output = evidence/'KGD-viscosity-through0p51002-r1-manuscript.json'
    snapshot = Path('.archive/KGD-viscosity-through0p51002-paper-snapshot-20261209-r1')
    assert not output.exists() and not snapshot.exists()
    paths = [Path(__file__), *[Path(p) for p in ['main.tex', 'defs.tex', 'all.bib']],
             *sorted(Path('sections').glob('*.tex')), comparison_path,
             *map(Path, comparison['bindings']), prior_path, predecessor_manifest,
             *[Path('build')/('main.'+s) for s in ['pdf', 'aux', 'log', 'fls']],
             Path('.agent-runtime/KGD-viscosity-through0p51002-paper-r1-build.log'),
             *images, *[Path(f['artifact']) for f in figures]]
    copied = []
    for source in dict.fromkeys(paths):
        destination = snapshot/source.resolve().relative_to(Path.cwd().resolve())
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        assert sha(source) == sha(destination)
        copied.append(dict(original=str(source), archived=str(destination), sha256=sha(source)))
    manifest = snapshot/'snapshot-manifest.json'
    manifest.write_text(json.dumps(dict(scope='Canonical source/PDF snapshot; no review verdict', files=copied), indent=2)+'\n')
    result = dict(passed=True, scope=__doc__, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
                  figure_count=len(figures), figures=figures, previous_figure_artifacts_unchanged=True,
                  previous_figure_placements_unchanged=all(a['page']==b['page'] for a,b in zip(prior['figures'],figures)),
                  viscosity_comparison=str(comparison_path), viscosity_text_page=pages[0],
                  rendered_pages_inspected=[str(p) for p in images],
                  previous_manifest=str(prior_path), previous_manifest_historical=True,
                  predecessor_generated_pdf_preserved=True, predecessor_snapshot=str(predecessor),
                  immutable_current_snapshot=str(snapshot), full_KGD_agreement_verified=False,
                  spatial_and_temporal_convergence_verified=False, physical_opening_range_verified=False,
                  bindings={str(p):sha(p) for p in [*paths, manifest, snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
