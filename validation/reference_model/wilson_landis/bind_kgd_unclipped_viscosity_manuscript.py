"""Bind the unclipped viscosity pressure result and preserve the canonical build."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import fitz


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    prior_path = evidence/'KGD-first-target-profile-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    comparison_path = evidence/'KGD-viscosity-unclipped-pressure-comparison-r1.json'
    comparison = json.loads(comparison_path.read_text())
    for source, digest in comparison['bindings'].items():
        assert sha(source) == digest, source
    assert comparison['comparison_completed'] and comparison['all_six_physical_checks_passed']
    last = comparison['unclipped_saved_states'][-1]
    assert abs(last['volume']-.15002) < 1e-12
    assert round(100*last['relative_excess_above_upper_stroke'], 2) == 6.86
    assert round(100*last['relative_midpoint_difference'], 2) == 17.55
    predecessor = Path('.archive/KGD-unclipped-viscosity-paper-predecessor-20261209-r1')
    recovery = json.loads((predecessor/'archive-manifest.json').read_text())
    assert recovery['all_changed_manuscript_sources_recovered_exactly']
    assert sha(predecessor/'sections/kgd_onset_window_checks.tex') == prior['bindings']['sections/kgd_onset_window_checks.tex']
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
    text_pages = [i+1 for i, page in enumerate(pdf) if '0.54806' in page.get_text()]
    assert text_pages == [67]
    for phrase in ['6.86%', '17.55%', 'not a statistical interval']:
        assert phrase in ' '.join(pdf[66].get_text().split())
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    snapshot = Path('.archive/KGD-unclipped-viscosity-paper-snapshot-20261209-r1')
    assert not snapshot.exists()
    sources = [Path('main.tex'), Path('defs.tex'), Path('all.bib'), *sorted(Path('sections').glob('*.tex'))]
    snapshot_files = [*sources, *[Path('build')/('main.'+s) for s in ['pdf','aux','log','fls']],
        *[Path(f['artifact']) for f in figures], comparison_path]
    copied = []
    for source in dict.fromkeys(snapshot_files):
        destination = snapshot/source
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        assert sha(source) == sha(destination)
        copied.append(dict(original=str(source), archived=str(destination), sha256=sha(source)))
    snapshot_manifest = snapshot/'snapshot-manifest.json'
    snapshot_manifest.write_text(json.dumps(dict(scope='Canonical source and PDF snapshot; no scientific review verdict', files=copied), indent=2)+'\n')
    images = [Path('build/KGD-unclipped-viscosity-paper-r1')/f'page-{p}.png' for p in [67, 69]]
    assert all(p.exists() for p in images)
    paths = [Path(__file__), *sources, comparison_path, prior_path,
        Path('build/main.pdf'), Path('build/main.aux'), Path('build/main.log'), Path('build/main.fls'),
        Path('.agent-runtime/KGD-unclipped-viscosity-paper-r1-build.log'),
        predecessor/'archive-manifest.json', predecessor/prior_path, snapshot_manifest,
        snapshot/'build/main.pdf', *images, *[Path(f['artifact']) for f in figures]]
    output = evidence/'KGD-unclipped-viscosity-pressure-r1-manuscript.json'
    assert not output.exists()
    result = dict(passed=True, scope=__doc__, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
        figure_count=len(figures), distinct_pdfs=len({f['artifact'] for f in figures}), figures=figures,
        previous_figure_artifacts_unchanged=True, previous_figure_placements_unchanged=all(
            old['page'] == new['page'] for old, new in zip(prior['figures'], figures)),
        quantitative_text_page=67, rendered_pages_inspected=[str(p) for p in images],
        standalone_comparison=str(comparison_path),
        previous_manifest=str(prior_path), previous_manifest_historical=True,
        predecessor_source_archive=str(predecessor), predecessor_generated_pdf_preserved=False,
        predecessor_archive_limitation='Archive path normalization failed before the rebuild; the old changed source was recovered exactly. Missing old PDF/aux/log copies are explicit in the recovery manifest.',
        immutable_current_snapshot=str(snapshot),
        full_KGD_agreement_verified=False, temporal_flux_gate_passed=False,
        physical_opening_range_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
