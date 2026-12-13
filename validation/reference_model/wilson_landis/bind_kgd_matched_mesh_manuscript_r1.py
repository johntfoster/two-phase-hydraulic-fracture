"""Bind the audited early matched-history mesh comparison to the manuscript."""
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
    prior_path = E / 'KGD-held-field-damage-verification-r2-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-matched-mesh-paper-predecessor-20261210-r1')
    preservation = checked(predecessor / 'snapshot-manifest.json')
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
    mesh_path = E / 'KGD-matched-mesh-comparison-r2.json'
    wake_path = E / 'KGD-matched-mesh-damage-wakes-r2.json'
    mesh, wakes = checked(mesh_path), checked(wake_path)
    assert mesh['passed'] and mesh['same_loaded_library']
    assert mesh['all_inherited_normalized_time_schedules_match']
    assert wakes['passed'] and wakes['matched_loading_history_verified']
    assert wakes['deformed_spacing_measured_independently']
    assert not mesh['mesh_convergence_rate_verified']
    assert not wakes['physical_viscosity_gate9_qualified']
    source = Path('sections/kgd_onset_window_checks.tex').read_text()
    assert '$0.09002$' in source
    for row in mesh['records']:
        for value, digits in [(row['inlet_pressure_over_sigma0'], 6), (row['tip'], 5),
                (row['damage_energy_per_contour_length_over_nominal_Gc'], 5)]:
            assert format(value, '.' + str(digits) + 'f') in source
    assert format(abs(100 * mesh['mesh_comparison']['inlet_pressure_over_sigma0']['relative_difference']), '.2f') in source
    assert format(100 * mesh['mesh_comparison']['tip']['relative_difference'], '.4f') in source
    for row in wakes['records']:
        profile = next(p for p in row['profiles'] if p['reference_x_over_tip'] == .5)
        assert format(profile['reference_damage_half_widths']['0.5'], '.5f') in source
        assert format(profile['first_deformed_normal_spacing'], '.8f') in source
    text = ' '.join(source.split())
    for phrase in ['same finite material, application library and complete accepted loading history',
                   'not a measured critical energy release rate',
                   'physical crack surfaces and an opening have not been identified',
                   'neither a convergence rate nor the cause of the later pressure discrepancy']:
        assert phrase in text, phrase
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
        row = dict(old, page=int(match[2]))
        assert row['artifact'] in fls
        assert re.search(r'Figure\s+' + str(row['figure']) + ':', pages[row['page'] - 1])
        figures.append(row)
    assert len(figures) == 15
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
    assert all(page >= 71 for page in changed_pages)
    inspected = sorted({near for page in changed_pages for near in [page - 1, page, page + 1]
                        if 1 <= near <= len(pdf)})
    folder = Path('build/KGD-matched-mesh-paper-r1')
    images = [folder / f'page-{page}.png' for page in inspected]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for page, image in zip(inspected, images):
            pdf[page - 1].get_pixmap(matrix=fitz.Matrix(1.3, 1.3)).save(image)
        print(json.dumps(dict(pages=len(pdf), changed_pages=changed_pages,
            rendered_pages=[str(p) for p in images], figure_pages={r['figure']: r['page'] for r in figures})))
        return
    assert all(path.exists() for path in images)
    output = E / 'KGD-matched-history-mesh-r1-manuscript.json'
    snapshot = Path('.archive/KGD-matched-mesh-paper-snapshot-20261210-r1')
    assert not output.exists() and not snapshot.exists()
    paths = list(dict.fromkeys([*map(Path, prior['bindings']), prior_path,
        predecessor / 'snapshot-manifest.json', Path(__file__), mesh_path, wake_path,
        *map(Path, mesh['bindings']), *map(Path, wakes['bindings']),
        Path('.agent-runtime/KGD-matched-mesh-paper-r1-build.log'), *images]))
    copies = []
    for path in paths:
        target = snapshot / path.resolve().relative_to(Path.cwd())
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        assert sha(path) == sha(target)
        copies.append(dict(original=str(path), archived=str(target), sha256=sha(path)))
    manifest = snapshot / 'snapshot-manifest.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, files=copies), indent=2) + '\n')
    record = dict(prior, scope=__doc__, passed=True, pages=len(pdf),
        manuscript_sha256=sha('build/main.pdf'), figures=figures,
        early_matched_history_mesh_evidence=str(mesh_path),
        early_matched_history_damage_wake_evidence=str(wake_path),
        early_mesh_pressure_sensitivity_verified=True,
        mesh_convergence_rate_verified=False, late_pressure_gap_cause_established=False,
        all_figure_artifact_bytes_unchanged=True, existing_figure_artifact_bytes_unchanged=True,
        only_figure14_artifact_replaced=False, all_live_figure_bindings_verified=True,
        figures_1_to13_pages_pixel_identical=True, existing_equation_numbers_preserved=True,
        reference_list_first_page=references[0], all_figures_before_reference_list=True,
        rendered_pages_inspected=[str(path) for path in images], changed_pages=changed_pages,
        changed_predecessor_bindings=changed, previous_manifest=str(prior_path),
        previous_manifest_historical=True, predecessor_snapshot=str(predecessor),
        immutable_current_snapshot=str(snapshot), scientific_acceptance_pending=True,
        full_KGD_agreement_verified=False, physical_opening_range_verified=False,
        bindings={str(path): sha(path) for path in [*paths, manifest, snapshot / 'build/main.pdf']})
    output.write_text(json.dumps(record, indent=2) + '\n')
    print(output, len(record['bindings']))


if __name__ == '__main__':
    main()
