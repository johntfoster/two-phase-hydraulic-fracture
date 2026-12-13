"""Bind the qualified pressure extension and preserve every earlier figure."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import os
import re
import shutil

import fitz
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected', action='store_true')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    prior_path = evidence / 'KGD-coupled-quadrature-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-through0p47-paper-predecessor-20261211-r1')
    preservation = predecessor / 'snapshot-manifest.json'
    for row in json.loads(preservation.read_text())['files']:
        assert sha(row['archived']) == row['sha256']
    assert sha(prior_path) == sha(predecessor / prior_path)
    allowed = {'sections/kgd_onset_window_checks.tex',
               *['build/main.' + ext for ext in ['pdf', 'aux', 'log', 'fls']]}
    changed = []
    for path, digest in prior['bindings'].items():
        if sha(path) != digest:
            relative = str(Path(path).resolve().relative_to(Path.cwd().resolve()))
            assert relative in allowed, relative
            changed.append(relative)
    qualification_path = evidence / 'KGD-fine-second-recovery-through0p47-qualification-r1-owner-execution.json'
    qualification = checked(qualification_path)
    assert qualification['passed'] and qualification['qualified_saved_states'] == 16
    assert qualification['native_checkpoint_counter'] == '0015'
    assert qualification['joined_accepted_pressure_records'] == 44
    render_path = evidence / 'KGD-full-coarse-and-fine-through0p47-history-paper-r1.json'
    render = checked(render_path)
    assert render['render_completed'] and render['fine_pressure_records'] == 44
    assert render['fine_native_loaded_states'] == 16
    assert render['fine_case'] == qualification['qualified_case']
    assert not render['full_KGD_agreement_verified']
    new_paths = [qualification_path, render_path]
    case = qualification['qualified_case']
    reports = [case + '-constraint-audits-r3-execution',
               qualification['native_readback'], qualification['qualified_profiles'],
               qualification['qualified_observations'], qualification['qualified_pressure_history'],
               'KGD-fine-second-recovery-through0p47-snapshot-r1',
               'KGD-history-renderer-r4-regression-r1']
    for name in reports:
        path = evidence / (name + '.json')
        report = checked(path)
        assert report.get('passed', True), name
        new_paths += [path, *map(Path, report.get('bindings', {}))]
    suite = checked(evidence / (case + '-constraint-audits-r3-execution.json'))
    assert suite['physical_tolerances_unchanged'] and len(suite['stages']) == 6
    for stage in suite['stages']:
        path = Path(stage['receipt'])
        report = checked(path)
        assert report['passed']
        new_paths += [path, *map(Path, report.get('bindings', {}))]
    new_paths += [*map(Path, qualification['bindings']), *map(Path, render['bindings']),
                  Path(__file__), Path('.agent-runtime/KGD-through0p47-paper-r1-build.log')]
    tex = Path('sections/kgd_onset_window_checks.tex').read_text()
    for token in ['0.47143449', '0.11677329', r'$0.94\%$']:
        assert token in tex
    observable = checked(evidence / (qualification['qualified_observations'] + '.json'))
    source = observable['source_pressure']
    assert f"{observable['inlet_pressure_over_sigma0'][-1]:.8f}" == '0.11677329'
    assert f"{100 * (1 - source['actual'][-1] / source['source_center'][-1]):.2f}" == '0.94'
    assert abs(source['actual'][-1] - source['source_center'][-1]) < source['source_half_stroke'][-1]
    aux = Path('build/main.aux').read_text()
    old_aux = (predecessor / 'build/main.aux').read_text()
    pdf = fitz.open('build/main.pdf')
    before = fitz.open(predecessor / 'build/main.pdf')
    texts = [page.get_text() for page in pdf]
    recorder = Path('build/main.fls').read_text()
    figures = []
    for old in prior['figures']:
        row = copy.deepcopy(old)
        if row['figure'] == 16:
            row.update(artifact=render['artifacts'][0], sha256=sha(render['artifacts'][0]),
                       evidence=str(render_path), fine_pressure_records=44,
                       fine_native_loaded_states=16,
                       fine_pressure_interval=render['fine_pressure_interval'],
                       fine_length_interval=render['fine_length_interval'])
        else:
            assert sha(row['artifact']) == row['sha256']
        match = re.search(r'\\newlabel\{' + re.escape(row['label']) + r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == row['figure']
        row['page'] = int(match[2])
        assert row['artifact'] in recorder
        assert re.search(r'Figure\s+' + str(row['figure']) + ':', texts[row['page'] - 1])
        figures.append(row)
    assert [row['figure'] for row in figures] == list(range(1, 17))
    for label, number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}', old_aux):
        assert re.search(r'\\newlabel\{' + re.escape(label) + r'\}\{\{' + re.escape(number) + r'\}', aux), label
    references = [i + 1 for i, text in enumerate(texts) if re.match(r'^References(?:\s|$)', text)]
    assert len(references) == 1 and all(row['page'] < references[0] for row in figures)
    log = Path('build/main.log').read_text()
    assert not any(token in log for token in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    pixel = lambda page: hashlib.sha256(page.get_pixmap().samples).hexdigest()
    for old, new in zip(prior['figures'][:13], figures[:13]):
        assert pixel(before[old['page'] - 1]) == pixel(pdf[new['page'] - 1]), old['label']
    changed_pages = [i + 1 for i in range(len(pdf)) if i >= len(before) or pixel(before[i]) != pixel(pdf[i])]
    inspection = sorted({j for i in changed_pages for j in [i - 1, i, i + 1] if 1 <= j <= len(pdf)})
    folder = Path('build/KGD-through0p47-paper-r1')
    images = [folder / f'page-{i}.png' for i in inspection]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for number, path in zip(inspection, images):
            pdf[number - 1].get_pixmap(matrix=fitz.Matrix(1.35, 1.35)).save(path)
        print(json.dumps(dict(pages=len(pdf), changed_pages=changed_pages,
                              inspection_pages=inspection, rendered_pages=list(map(str, images))), indent=2))
        return
    assert all(path.exists() for path in images)
    output = evidence / 'KGD-through0p47-r1-manuscript.json'
    snapshot = Path('.archive/KGD-through0p47-paper-snapshot-20261211-r1')
    assert not output.exists() and not snapshot.exists()
    paths = list(dict.fromkeys([*map(Path, prior['bindings']), prior_path, preservation, *new_paths, *images]))
    old_snapshot = Path(prior['immutable_current_snapshot'])
    archived = []
    for path in paths:
        relative = path.resolve().relative_to(Path.cwd().resolve())
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = sha(path)
        frozen = old_snapshot / relative
        if target.exists():
            assert sha(target) == digest
        elif frozen.is_file() and sha(frozen) == digest:
            os.link(frozen, target)
        else:
            shutil.copy2(path, target)
        assert sha(target) == digest
        archived.append(dict(original=str(path), archived=str(target), sha256=digest))
    frozen_manifest = snapshot / 'snapshot-manifest.json'
    frozen_manifest.write_text(json.dumps(dict(scope=__doc__, files=archived), indent=2) + '\n')
    result = copy.deepcopy(prior)
    result.update(scope=__doc__, passed=True, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
                  figures=figures, figure_count=16, all_live_figure_bindings_verified=True,
                  all_figures_before_reference_list=True, reference_list_first_page=references[0],
                  replaced_live_figure_numbers=[16], all_figure_artifacts_unchanged=False,
                  figure_artifacts_1_to15_unchanged=True, existing_equation_numbers_preserved=True,
                  fine_pressure_records=44, fine_native_loaded_states=16,
                  fine_native_counter='0015', fine_pressure_observations=44,
                  fine_history_count_scope='Latest qualified pressure history; Figure14 retains its earlier target25 source.',
                  distinct_figure_artifact_pdfs=len({row['artifact'] for row in figures}),
                  qualified_fine_endpoint=qualification['normalized_endpoint'],
                  full_KGD_agreement_verified=False, full_mesh_time_convergence_verified=False,
                  previous_manifest=str(prior_path), previous_manifest_historical=True,
                  predecessor_snapshot=str(predecessor), immutable_current_snapshot=str(snapshot),
                  rendered_pages_inspected=list(map(str, images)), changed_pages=changed_pages,
                  changed_predecessor_bindings=changed,
                  bindings={str(path): sha(path) for path in [*paths, frozen_manifest, snapshot / 'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, len(result['bindings']), 'bindings', flush=True)


if __name__ == '__main__':
    main()
