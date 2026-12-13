"""Bind the qualified fine target25 and local timestep/integration evidence.

Preserve the complete predecessor and every unrelated figure. This working
snapshot does not certify full-range KGD recovery or physical crack opening.
"""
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
from kgd_single_water_input_reduction import reduction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    prior_path = E / 'KGD-four-stage-matched-mesh-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-fine-target25-paper-predecessor-20261211-r1')
    preserved_path = predecessor / 'snapshot-manifest.json'
    preserved = json.loads(preserved_path.read_text())
    for row in preserved['files']:
        assert sha(row['archived']) == row['sha256']
    assert sha(prior_path) == sha(predecessor / prior_path)
    allowed = {'sections/kgd_onset_window_checks.tex', *['build/main.' + s for s in ['pdf', 'aux', 'log', 'fls']]}
    changed = []
    for path, digest in prior['bindings'].items():
        if sha(path) != digest:
            relative = str(Path(path).resolve().relative_to(Path.cwd().resolve()))
            assert relative in allowed, relative
            changed.append(relative)
    names = [
        'KGD-coarse-fine-target25-and-coarse-later-profiles-paper-r2',
        'KGD-full-coarse-and-partial-fine-toughness-history-paper-r1',
        'KGD-fine-first-target25-prefix-qualification-r1-owner-execution',
        'KGD-fine-first-target25-accepted-prefix-r1-qualified-observables-r1',
        'KGD-fine-first-target25-accepted-prefix-r1-qualified-profiles-r1',
        'KGD-fine-qualified-pressure-history-through-target25-r1',
        'KGD-coarse-temporal-refinement-recovered-comparison-r2',
        'KGD-coarse-temporal-recovered-qualified-histories-r1',
        'KGD-temporal-report-serialization-failure-r1',
        'KGD-temporal-energy-quadrature-r1',
        'KGD-first-row-split-quadrature-r1'
    ]
    reports = [E / (n + '.json') for n in names]
    profile_render, pressure_render, owner, observations, profiles, pressure, temporal, qualification, failure, quadrature, split = [checked(p) for p in reports]
    assert profile_render['render_completed'] and pressure_render['render_completed']
    assert profile_render['fine_available_target_lengths'] == [25.]
    assert profile_render['fine_unavailable_target_lengths'] == [50., 75.]
    assert owner['passed'] and owner['qualified_saved_states'] == 11
    assert owner['native_checkpoint_counter'] == '0010'
    assert profiles['target_profiles'][0]['available'] and not profiles['all_target_lengths_available']
    assert pressure['passed'] and pressure['joined_accepted_records'] == 39
    assert temporal['passed'] and qualification['passed']
    assert temporal['all_cases_six_checks_and_explicit_native_readbacks_passed']
    assert not temporal['complete_history_time_convergence_verified']
    assert not failure['passed'] and not failure['new_simulations_required']
    assert quadrature['passed'] and split['passed']
    assert not quadrature['pressure_gap_cause_established']
    fine_case = owner['qualified_case']
    new_paths = list(reports)
    reductions = []
    for case in [fine_case, profile_render['case'], pressure_render['case']]:
        row, paths = reduction(case)
        reductions.append(row)
        new_paths += paths
    suite_path = E / (fine_case + '-constraint-audits-r3-execution.json')
    suite = checked(suite_path)
    assert suite['passed'] and len(suite['stages']) == 6 and suite['physical_tolerances_unchanged']
    native_path = E / (fine_case + '-end-native-readback-r1.json')
    assert checked(native_path)['exact_native_replay_verified']
    new_paths += [suite_path, native_path, Path('build/reference-model/wilson-landis') / (fine_case + '.e')]
    for row in suite['stages']:
        assert checked(row['receipt'])['passed']
        new_paths.append(Path(row['receipt']))
    for artifact in profile_render['artifacts'] + pressure_render['artifacts']:
        new_paths.append(Path(artifact))
    new_paths += [Path('validation/reference_model/wilson_landis') / name for name in [
        'render_kgd_target_profiles_paper_r5.py', 'render_kgd_full_toughness_history_paper_r3.py',
        'kgd_single_water_input_reduction.py', 'compare_kgd_temporal_refinement_r2.py',
        'check_temporal_energy_quadrature_r1.py', 'check_first_row_split_quadrature_r1.py']]
    new_paths.append(Path(quadrature['per_cell_arrays']))
    for temporal_case in qualification['qualified_cases']:
        temporal_run_path = E/(temporal_case+'.json')
        temporal_run = checked(temporal_run_path)
        temporal_suite_path = E/(temporal_case+'-constraint-audits-r3-execution.json')
        temporal_suite = checked(temporal_suite_path)
        new_paths += [temporal_run_path, temporal_suite_path,
            E/(temporal_case+'-end-explicit-native-readback-r1.json'),
            Path('build/reference-model/wilson-landis')/(temporal_case+'.e'),
            Path(temporal_run['command'][temporal_run['command'].index('-i')+1])]
        for stage in temporal_suite['stages']:
            new_paths.append(Path(stage['receipt']))
    new_paths += list(map(Path, failure['bindings']))
    tex = Path('sections/kgd_onset_window_checks.tex').read_text()
    for token in ['24.9127', '0.41086808', r'$5.70\%$', r'$6.36\%$', '0.43039933', '0.12040914',
                  r'$9.50\times10^{-9}$', r'$4.40\times10^{-9}$', r'$6.96\times10^{-9}$', r'$2.24\%$', r'$45.3\%$']:
        assert token in tex, token
    fine = profile_render['fine_measurements'][0]
    assert round(fine['actual_half_length'], 4) == 24.9127
    by_height = {r['reference_height']: r for r in fine['height_comparisons']}
    assert f"{100*by_height[1.]['relative_plotted_L2_difference']:.2f}" == '5.70'
    assert f"{100*by_height[2.]['relative_plotted_L2_difference']:.2f}" == '6.36'
    last_difference = temporal['adjacent_comparisons'][-1]
    assert abs(last_difference['differences']['pressure']['relative'] / 9.50e-9 - 1) < .001
    assert abs(abs(last_difference['differences']['half_damage_tip']['relative']) / 4.40e-9 - 1) < .001
    rules = {r['order']: r for r in quadrature['records']}
    assert f"{100*(1-rules[4]['reference_bulk_energy']/rules[12]['reference_bulk_energy']):.2f}" == '2.24'
    local = {r['order']: r for r in split['records']}
    assert f"{100*(1-local[4]['compressive_elastic_energy']/local[48]['compressive_elastic_energy']):.1f}" == '45.3'
    aux = Path('build/main.aux').read_text()
    old_aux = (predecessor / 'build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    pdf = fitz.open('build/main.pdf')
    before = fitz.open(predecessor / 'build/main.pdf')
    texts = [p.get_text() for p in pdf]
    replacements = {14: (profile_render['artifacts'][0], reports[0]), 16: (pressure_render['artifacts'][0], reports[1])}
    figures = []
    for old in prior['figures']:
        row = copy.deepcopy(old)
        match = re.search(r'\\newlabel\{' + re.escape(row['label']) + r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == row['figure']
        row['page'] = int(match[2])
        number = row['figure']
        if number in replacements:
            artifact, evidence = replacements[number]
            row.update(artifact=artifact, evidence=str(evidence), sha256=sha(artifact),
                classification='Audited single-water finite-material benchmark; complete coarse and available fine data; no physical opening or full convergence claim')
            row.pop('available_target_lengths', None)
            row.update(fine_available_target_lengths=[25.], fine_unavailable_target_lengths=[50.,75.])
        else:
            assert row['sha256'] == sha(row['artifact'])
        assert row['artifact'] in recorder
        assert re.search(r'Figure\s+' + str(number) + ':', texts[row['page']-1])
        figures.append(row)
    assert [r['figure'] for r in figures] == list(range(1, 17))
    for label, number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}', old_aux):
        assert re.search(r'\\newlabel\{' + re.escape(label) + r'\}\{\{' + re.escape(number) + r'\}', aux), label
    references = [i+1 for i,t in enumerate(texts) if re.match(r'^References(?:\s|$)', t)]
    assert len(references) == 1 and all(r['page'] < references[0] for r in figures)
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    pixel = lambda page: hashlib.sha256(page.get_pixmap().samples).hexdigest()
    for old, new in zip(prior['figures'][:13], figures[:13]):
        assert pixel(before[old['page']-1]) == pixel(pdf[new['page']-1]), old['label']
    changed_pages = [i+1 for i in range(len(pdf)) if i >= len(before) or pixel(before[i]) != pixel(pdf[i])]
    inspect_pages = sorted({j for i in changed_pages for j in [i-1,i,i+1] if 1 <= j <= len(pdf)})
    folder = Path('build/KGD-fine-target25-paper-r2')
    images = [folder / f'page-{i}.png' for i in inspect_pages]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for number, image in zip(inspect_pages, images):
            pdf[number-1].get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(image)
        print(json.dumps(dict(pages=len(pdf), changed_pages=changed_pages, inspected_pages=inspect_pages,
            rendered_pages=[str(p) for p in images], figures=figures[-3:]), indent=2))
        return
    assert all(path.exists() for path in images)
    snapshot = Path('.archive/KGD-fine-target25-paper-snapshot-20261211-r1')
    output = E / 'KGD-fine-target25-and-temporal-r1-manuscript.json'
    assert not snapshot.exists() and not output.exists()
    paths = [*map(Path, prior['bindings']), prior_path, preserved_path, Path(__file__), *new_paths,
        Path('.agent-runtime/KGD-fine-target25-paper-r2-final-build-checked.log'), *images]
    prior_snapshot = Path(prior['immutable_current_snapshot'])
    archived = []
    for path in dict.fromkeys(paths):
        relative = path.resolve().relative_to(Path.cwd().resolve())
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = sha(path)
        frozen = prior_snapshot / relative
        link_source = None
        if frozen.is_file() and sha(frozen) == digest:
            os.link(frozen, target)
            link_source = str(frozen)
        else:
            shutil.copy2(path, target)
        assert sha(target) == digest
        archived.append(dict(original=str(path), archived=str(target), sha256=digest,
            immutable_predecessor_link_source=link_source))
    snapshot_manifest = snapshot / 'snapshot-manifest.json'
    snapshot_manifest.write_text(json.dumps(dict(scope='Immutable working manuscript/evidence snapshot; unchanged bytes share storage only with the immutable predecessor.', files=archived), indent=2) + '\n')
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, pages=len(pdf),
        manuscript_sha256=sha('build/main.pdf'), figure_count=16, figures=figures,
        distinct_figure_artifact_pdfs=len({r['artifact'] for r in figures}),
        all_live_figure_bindings_verified=True, all_figures_before_reference_list=True,
        reference_list_first_page=references[0], replaced_live_figure_numbers=[14,16],
        unrelated_live_figure_artifacts_unchanged=True, old_figure_artifacts_preserved_byte_for_byte=True,
        figures_1_to13_pages_pixel_identical=True, existing_equation_numbers_preserved=True,
        fine_target25_qualified=True, fine_target50_and75_qualified=False,
        fine_native_loaded_states=11, fine_native_counter='0010', fine_pressure_observations=39,
        fine_selected_target25_state=fine['selected_accepted_state'],
        fine_selected_target25_half_length=fine['actual_half_length'],
        fine_selected_target25_normalized_volume=fine['comparison_time'],
        local_coarse_timestep_sensitivity_verified=True, late_or_fine_mesh_time_convergence_verified=False,
        elastic_energy_quadrature_sensitivity_reported=True, pressure_gap_cause_established=False,
        six_check_work_includes_endpoint_damage_constraints=True,
        new_single_water_input_reductions=reductions, rendered_pages_inspected=[str(p) for p in images],
        changed_pages=changed_pages, changed_predecessor_bindings=changed,
        previous_manifest=str(prior_path), previous_manifest_historical=True,
        predecessor_snapshot=str(predecessor), immutable_current_snapshot=str(snapshot),
        scientific_acceptance_pending=True, full_KGD_agreement_verified=False,
        physical_opening_range_verified=False, publication_authorized=False,
        bindings={str(p): sha(p) for p in [*dict.fromkeys(paths), snapshot_manifest, snapshot / 'build/main.pdf']}
    ), indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
