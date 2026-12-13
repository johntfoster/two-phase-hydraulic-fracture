"""Bind the third matched-history KGD mesh comparison in the live manuscript."""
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
    prior_path = E / 'KGD-later-matched-mesh-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-third-matched-mesh-paper-predecessor-20261210-r1')
    preservation_path = predecessor / 'snapshot-manifest.json'
    preservation = checked(preservation_path)
    for row in preservation['files']:
        assert sha(row['archived']) == row['sha256']
    assert sha(prior_path) == sha(predecessor / prior_path)
    allowed = {'sections/kgd_onset_window_checks.tex',
               *['build/main.' + suffix for suffix in ['pdf', 'aux', 'log', 'fls']]}
    changed = []
    for path, digest in prior['bindings'].items():
        if sha(path) != digest:
            relative = str(Path(path).resolve().relative_to(Path.cwd()))
            assert relative in allowed, relative
            changed.append(relative)
    receipts = [E / (name + '.json') for name in [
        'KGD-matched-mesh-comparison-through0p212743-r1',
        'KGD-matched-mesh-damage-wakes-through0p212743-r1',
        'KGD-matched-mesh-through0p212743-r1-owner-execution',
        'KGD-matched-mesh-three-stage-summary-r1',
        'KGD-matched-mesh-published-pressure-three-stage-r1']]
    reports = [checked(path) for path in receipts]
    assert all(report.get('passed', report.get('evaluation_completed', False)) for report in reports)
    comparison = reports[0]
    assert comparison['matched_normalized_volume'] == .21274308349609375
    assert comparison['all_inherited_normalized_time_schedules_match']
    coarse, fine = comparison['records']
    source = Path('sections/kgd_onset_window_checks.tex').read_text()
    for record in [coarse, fine]:
        assert format(record['inlet_pressure_over_sigma0'], '.6f') in source
        for key in ['tip', 'damage_energy_per_contour_length_over_nominal_Gc']:
            assert format(record[key], '.5f') in source
    assert '7.90\\%' in source and '1.03\\%' in source
    published = reports[-1]['records'][-1]
    assert published['meshes'][1]['inside_extracted_stroke']
    for record in published['meshes']:
        percent = abs(record['signed_relative_midpoint_difference']) * 100
        assert format(percent, '.2f') + '\\%' in source
    pdf = fitz.open('build/main.pdf')
    old_pdf = fitz.open(predecessor / 'build/main.pdf')
    aux = Path('build/main.aux').read_text()
    old_aux = (predecessor / 'build/main.aux').read_text()
    fls = Path('build/main.fls').read_text()
    pages = [' '.join(page.get_text().split()) for page in pdf]
    assert any('0.165724' in page and '0.152628' in page and '7.90%' in page for page in pages)
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        match = re.search(r'\\newlabel\{' + re.escape(old['label']) + r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == old['figure']
        assert old['artifact'] in fls
        page = int(match[2])
        assert re.search(r'Figure\s+' + str(old['figure']) + ':', pages[page - 1])
        figures.append(dict(old, page=page))
    assert len(figures) == 16
    for label, number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}', old_aux):
        assert re.search(r'\\newlabel\{' + re.escape(label) + r'\}\{\{' + re.escape(number) + r'\}', aux), label
    log = Path('build/main.log').read_text()
    assert not any(text in log for text in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    pixel = lambda page: hashlib.sha256(page.get_pixmap().samples).hexdigest()
    for old, current in zip(prior['figures'][:13], figures[:13]):
        assert pixel(old_pdf[old['page'] - 1]) == pixel(pdf[current['page'] - 1])
    changed_pages = [i + 1 for i in range(len(pdf)) if i >= len(old_pdf) or pixel(pdf[i]) != pixel(old_pdf[i])]
    assert all(page >= 72 for page in changed_pages)
    inspected = sorted({near for page in changed_pages for near in [page - 1, page, page + 1]
                        if 1 <= near <= len(pdf)})
    folder = Path('build/KGD-third-matched-mesh-paper-r1')
    images = [folder / f'page-{page}.png' for page in inspected]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for page, image in zip(inspected, images):
            pdf[page - 1].get_pixmap(matrix=fitz.Matrix(1.3, 1.3)).save(image)
        print(json.dumps(dict(pages=len(pdf), changed_pages=changed_pages,
            rendered_pages=[str(path) for path in images], figure_pages={r['figure']: r['page'] for r in figures})))
        return
    assert all(path.exists() for path in images)
    references = [i + 1 for i, page in enumerate(pages) if page.startswith('References ')]
    assert len(references) == 1 and all(row['page'] < references[0] for row in figures)
    output = E / 'KGD-third-matched-mesh-r1-manuscript.json'
    snapshot = Path('.archive/KGD-third-matched-mesh-paper-snapshot-20261210-r1')
    assert not output.exists() and not snapshot.exists()
    old_snapshot = Path(prior['immutable_current_snapshot']) / 'snapshot-manifest.json'
    old_files = checked(old_snapshot)['files']
    reusable = {str(Path(row['original']).resolve()): row for row in old_files}
    paths = list(dict.fromkeys([*map(Path, prior['bindings']), prior_path,
        preservation_path, Path(__file__), *receipts,
        *[Path(path) for report in reports for path in report['bindings']],
        Path('.agent-runtime/KGD-third-matched-mesh-paper-r1-build.log'), *images]))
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
    result = dict(prior, scope=__doc__, passed=True, pages=len(pdf),
        manuscript_sha256=sha('build/main.pdf'), figures=figures,
        third_matched_mesh_evidence=str(receipts[0]),
        full_KGD_agreement_verified=False, physical_opening_range_verified=False,
        all_figure_artifact_bytes_unchanged=True, all_live_figure_bindings_verified=True,
        existing_equation_numbers_preserved=True, figures_1_to13_pages_pixel_identical=True,
        reference_list_first_page=references[0], all_figures_before_reference_list=True,
        rendered_pages_inspected=[str(path) for path in images], changed_pages=changed_pages,
        changed_predecessor_bindings=changed, previous_manifest=str(prior_path),
        previous_manifest_historical=True, predecessor_snapshot=str(predecessor),
        immutable_current_snapshot=str(snapshot), scientific_acceptance_pending=True,
        bindings={str(path): sha(path) for path in [*paths, manifest, snapshot / 'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, len(result['bindings']))


if __name__ == '__main__':
    main()
