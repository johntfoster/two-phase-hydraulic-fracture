"""Bind the complete qualified toughness history and its new manuscript figure.

Preserve earlier figure artifacts and reuse immutable archived inputs when
forming the new scientific snapshot. Copy every new or changed bound file.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil

import fitz
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    prior_path = E / 'KGD-matched-history-mesh-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-full-range-paper-predecessor-20261210-r1')
    preservation = checked(predecessor / 'snapshot-manifest.json')
    for row in preservation['files']:
        assert sha(row['archived']) == row['sha256']
    assert sha(prior_path) == sha(predecessor / prior_path)
    allowed = {'sections/kgd_onset_window_checks.tex',
               *['build/main.' + s for s in ['pdf', 'aux', 'log', 'fls']]}
    changed = []
    for path, digest in prior['bindings'].items():
        if sha(path) != digest:
            relative = str(Path(path).resolve().relative_to(Path.cwd()))
            assert relative in allowed, relative
            changed.append(relative)
    names = ['KGD-full-toughness-range-qualified-r1',
             'KGD-full-toughness-history-paper-r2',
             'KGD-full-toughness-range-input-reduction-r1']
    receipts = [E / (name + '.json') for name in names]
    summary, render, reduction = [checked(path) for path in receipts]
    assert summary['original_six_physical_audits_and_fresh_native_readback_passed']
    assert summary['complete_published_pressure_volume_range_covered']
    assert render['render_completed'] and reduction['passed']
    assert reduction['flow_closure'] == 'wilson_landis_flux_gradient'
    source = Path('sections/kgd_onset_window_checks.tex').read_text()
    assert '$227$' in source and '$226$' in source and '$3.51002$' in source
    assert format(summary['normalized_inlet_pressure_endpoint'], '.8f') in source
    last = summary['last_saved_state_within_extracted_source_range']
    for key in ['normalized_volume', 'normalized_inlet_pressure',
                'published_stroke_midpoint', 'published_stroke_half_width']:
        assert format(last[key], '.8f') in source
    assert format(100 * last['relative_pressure_midpoint_difference'], '.2f') in source
    assert 'named Wilson--Landis flux-gradient flow option' in ' '.join(source.split())
    assert 'physical grain compliance cannot explain its discrepancy' in ' '.join(source.split())
    pdf = fitz.open('build/main.pdf')
    old_pdf = fitz.open(predecessor / 'build/main.pdf')
    aux = Path('build/main.aux').read_text()
    old_aux = (predecessor / 'build/main.aux').read_text()
    fls = Path('build/main.fls').read_text()
    pages = [' '.join(page.get_text().split()) for page in pdf]
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        match = re.search(r'\\newlabel\{' + re.escape(old['label']) + r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == old['figure']
        figures.append(dict(old, page=int(match[2])))
    artifact = render['artifacts'][0]
    label = 'fig:kgd-full-toughness-history'
    match = re.search(r'\\newlabel\{' + label + r'\}\{\{(\d+)\}\{(\d+)\}', aux)
    assert match and int(match[1]) == 16
    figures.append(dict(figure=16, label=label, page=int(match[2]), artifact=artifact,
                        sha256=sha(artifact), classification='constant-saturation single-water benchmark reduction',
                        flow_closure=reduction['flow_closure'], input_reduction_evidence=str(receipts[2])))
    for row in figures:
        assert row['artifact'] in fls
        assert re.search(r'Figure\s+' + str(row['figure']) + ':', pages[row['page'] - 1])
    for label, number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}', old_aux):
        assert re.search(r'\\newlabel\{' + re.escape(label) + r'\}\{\{' + re.escape(number) + r'\}', aux), label
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    references = [i + 1 for i, page in enumerate(pages) if page.startswith('References ')]
    assert len(references) == 1 and all(row['page'] < references[0] for row in figures)
    pixel = lambda page: hashlib.sha256(page.get_pixmap().samples).hexdigest()
    for before, after in zip(prior['figures'][:13], figures[:13]):
        assert pixel(old_pdf[before['page'] - 1]) == pixel(pdf[after['page'] - 1]), before['label']
    changed_pages = [i + 1 for i in range(len(pdf)) if i >= len(old_pdf) or pixel(pdf[i]) != pixel(old_pdf[i])]
    assert all(page >= 72 for page in changed_pages)
    inspected = sorted({near for page in changed_pages for near in [page - 1, page, page + 1]
                        if 1 <= near <= len(pdf)})
    folder = Path('build/KGD-full-range-paper-r2')
    images = [folder / f'page-{page}.png' for page in inspected]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for page, image in zip(inspected, images):
            pdf[page - 1].get_pixmap(matrix=fitz.Matrix(1.3, 1.3)).save(image)
        print(json.dumps(dict(pages=len(pdf), changed_pages=changed_pages,
            rendered_pages=[str(p) for p in images], figure_pages={r['figure']: r['page'] for r in figures})))
        return
    assert all(path.exists() for path in images)
    output = E / 'KGD-full-toughness-range-r1-manuscript.json'
    snapshot = Path('.archive/KGD-full-range-paper-snapshot-20261210-r1')
    assert not output.exists() and not snapshot.exists()
    old_snapshot = Path(prior['immutable_current_snapshot']) / 'snapshot-manifest.json'
    old_files = checked(old_snapshot)['files']
    reusable = {str(Path(row['original']).resolve()): row for row in old_files}
    paths = list(dict.fromkeys([*map(Path, prior['bindings']), prior_path,
        predecessor / 'snapshot-manifest.json', Path(__file__), *receipts,
        *[Path(path) for record in [summary, render, reduction] for path in record['bindings']],
        Path('.agent-runtime/KGD-full-range-paper-r1-build.log'), *images]))
    files = []
    for path in paths:
        digest = sha(path)
        old = reusable.get(str(path.resolve()))
        if old and old['sha256'] == digest:
            target = Path(old['archived'])
            assert sha(target) == digest
        elif path.resolve().is_relative_to(Path('.archive').resolve()):
            target = path
        else:
            target = snapshot / path.resolve().relative_to(Path.cwd())
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            assert sha(target) == digest
        files.append(dict(original=str(path), archived=str(target), sha256=digest))
    snapshot.mkdir(parents=True, exist_ok=True)
    manifest = snapshot / 'snapshot-manifest.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, reused_immutable_snapshot=str(old_snapshot),
        files=files), indent=2) + '\n')
    record = dict(prior, scope=__doc__, passed=True, pages=len(pdf),
        manuscript_sha256=sha('build/main.pdf'), figures=figures,
        full_toughness_range_evidence=str(receipts[0]), full_toughness_render_evidence=str(receipts[1]),
        full_toughness_input_reduction_evidence=str(receipts[2]),
        full_published_toughness_pressure_range_covered=True,
        full_KGD_agreement_verified=False, physical_opening_range_verified=False,
        all_figure_artifact_bytes_unchanged=False, existing_figure_artifact_bytes_unchanged=True,
        all_live_figure_bindings_verified=True, figures_1_to13_pages_pixel_identical=True,
        existing_equation_numbers_preserved=True, reference_list_first_page=references[0],
        all_figures_before_reference_list=True, rendered_pages_inspected=[str(p) for p in images],
        changed_pages=changed_pages, changed_predecessor_bindings=changed,
        previous_manifest=str(prior_path), previous_manifest_historical=True,
        predecessor_snapshot=str(predecessor), immutable_current_snapshot=str(snapshot),
        scientific_acceptance_pending=True,
        bindings={str(path): sha(path) for path in [*paths, manifest, snapshot / 'build/main.pdf']})
    output.write_text(json.dumps(record, indent=2) + '\n')
    print(output, len(record['bindings']))


if __name__ == '__main__':
    main()
