"""Bind all three attained toughness profiles and current qualified endpoints.

Preserve the predecessor, every unrelated figure, equation numbering and
the distinction between displacement traces and physical crack openings.
This working manuscript update supplies no full KGD acceptance.
"""
from pathlib import Path
import argparse, json, re, shutil
import fitz
from verify_kgd_bracket_prefix import checked, sha, compare_prefix
from bind_joint_path_43_state_manuscript import reduction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    prior_path = E / 'KGD-joint-path-through0p51002-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    predecessor = Path('.archive/KGD-all-three-target-profiles-paper-predecessor-20261210-r1')
    preserved = json.loads((predecessor / 'snapshot-manifest.json').read_text())
    assert sha(prior_path) == sha(predecessor / prior_path)
    for row in preserved['files']:
        assert sha(row['archived']) == row['sha256']
    allowed = {'sections/kgd_onset_window_checks.tex', *['build/main.' + s for s in ['pdf', 'aux', 'log', 'fls']]}
    changed = []
    for path, digest in prior['bindings'].items():
        if sha(path) != digest:
            relative = str(Path(path).resolve().relative_to(Path.cwd().resolve()))
            assert relative in allowed, relative
            changed.append(relative)
    coarse = 'KGD-predictor-profile-t2p51002-r1'
    fine = 'KGD-fine-predictor-hash-reuse-long-r1'
    reductions = []
    correction = E / 'KGD-three-target-manifest-availability-correction-r1.json'
    assert checked(correction)['passed']
    new_paths = [correction, E / 'KGD-all-three-target-profiles-r1-manuscript.json']
    for case, frames in [(coarse, 176), (fine, 18)]:
        execution = E / (case + '.json')
        suite_path = E / (case + '-constraint-audits-r3-execution.json')
        native_path = E / (case + '-end-native-readback-r1.json')
        run, suite, native = [checked(p) for p in [execution, suite_path, native_path]]
        assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['resource_guard'] is None
        assert len(run['history']) == frames
        assert suite['passed'] and suite['physical_tolerances_unchanged']
        assert {r['label'] for r in suite['stages']} == {'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
        assert native['exact_native_replay_verified'] and native['all_ranks_library_verified']
        assert len(native['solution_field_differences']) == 21
        new_paths += [execution, suite_path, native_path]
        for stage in suite['stages']:
            gate = checked(stage['receipt'])
            assert gate['passed'] and gate['case'] == case
            new_paths.append(Path(stage['receipt']))
        row, paths = reduction(case)
        reductions.append(row)
        new_paths += paths
    fine_owner_path = E / (fine + '-owner-execution.json')
    fine_owner = checked(fine_owner_path)
    assert fine_owner['passed'] and fine_owner['exact_inherited_prefix']['prefix_frames'] == 17
    assert fine_owner['exact_inherited_prefix']['complete_frames'] == 18
    new_paths.append(fine_owner_path)
    prefix = compare_prefix(
        Path('build/reference-model/wilson-landis/KGD-constraint-profile-range-mpi4-t1p31002-r3.e'),
        Path('build/reference-model/wilson-landis') / (coarse + '.e'))
    assert prefix['prefix_frames'] == 89 and prefix['complete_frames'] == 176
    names = [coarse + '-qualified-profiles-r1', coarse + '-qualified-observables-r1',
             coarse + '-WL-figure7-target-profiles-r1', 'KGD-all-three-target-profiles-paper-r1']
    reports = [E / (name + '.json') for name in names]
    profiles, observables, standalone, render = [checked(p) for p in reports]
    assert render['render_completed'] and render['all_requested_profiles_available']
    assert render['measurements'] == standalone['measurements']
    assert [r['target_half_length'] for r in profiles['target_profiles']] == [25., 50., 75.]
    assert all(r['available'] for r in profiles['target_profiles'])
    source = Path('sections/kgd_onset_window_checks.tex').read_text()
    endpoint = dict(normalized_volume=observables['comparison_injected_volume'][-1],
                    pressure=observables['inlet_pressure_over_sigma0'][-1],
                    published_center=observables['source_pressure']['source_center'][-1],
                    published_half_stroke=observables['source_pressure']['source_half_stroke'][-1])
    endpoint['relative_pressure_gap'] = endpoint['pressure'] / endpoint['published_center'] - 1
    for value in ['0.10502', 'eighteen saved states', '$31$ updates', r'1.70\times10^{-13}',
                  '$175$', '2.51002', f"{endpoint['pressure']:.8f}", f"{endpoint['published_center']:.8f}",
                  f"{endpoint['published_half_stroke']:.8f}", f"{100*endpoint['relative_pressure_gap']:.2f}"]:
        assert value in source, value
    for row in render['measurements']:
        assert f"{row['actual_half_length']:.4f}" in source
        assert f"{row['comparison_time']:.8f}" in source
        for height in row['height_comparisons']:
            assert f"{100*height['relative_plotted_L2_difference']:.2f}" in source
    assert 'as unavailable' not in source.split(r'\label{sec:kgd-first-target-profile}')[1].split(r'\subsubsection{Viscosity-regime')[0]
    pdf = fitz.open('build/main.pdf')
    before = fitz.open(predecessor / 'build/main.pdf')
    aux = Path('build/main.aux').read_text()
    old_aux = (predecessor / 'build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    texts = [' '.join(page.get_text().split()) for page in pdf]
    artifact = Path(render['artifacts'][0])
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        row = dict(old)
        m = re.search(r'\\newlabel\{' + re.escape(old['label']) + r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert m and int(m[1]) == old['figure']
        row.update(figure=int(m[1]), page=int(m[2]))
        if row['label'] == 'fig:kgd-first-target-profile':
            row.update(artifact=str(artifact), sha256=sha(artifact), evidence=str(reports[-1]),
                       classification='Audited single-water KGD reduction; three attained targets; declared reference-height displacement traces',
                       available_target_lengths=[25., 50., 75.], physical_opening_agreement_verified=False)
        assert row['artifact'] in recorder
        assert re.search(r'Figure\s+' + str(row['figure']) + ':', texts[row['page'] - 1])
        figures.append(row)
    assert len(figures) == 15
    reference_pages = [i + 1 for i, t in enumerate(texts) if t.startswith('References ')]
    assert len(reference_pages) == 1 and all(r['page'] < reference_pages[0] for r in figures)
    for label, number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}', old_aux):
        assert re.search(r'\\newlabel\{' + re.escape(label) + r'\}\{\{' + re.escape(number) + r'\}', aux), label
    log = Path('build/main.log').read_text()
    assert not any(t in log for t in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    pixel = lambda p: sha_pixels(p)
    for old, new in zip(prior['figures'][:13], figures[:13]):
        assert pixel(before[old['page'] - 1]) == pixel(pdf[new['page'] - 1]), old['label']
    changed_pages = [i + 1 for i in range(len(pdf)) if i >= len(before) or pixel(pdf[i]) != pixel(before[i])]
    assert all(i >= 68 for i in changed_pages), changed_pages
    inspected = sorted({j for i in changed_pages for j in [i-1, i, i+1] if 1 <= j <= len(pdf)})
    folder = Path('build/KGD-all-three-target-profiles-paper-r1')
    images = [folder / f'page-{p}.png' for p in inspected]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for page, image in zip(inspected, images):
            pdf[page-1].get_pixmap(matrix=fitz.Matrix(1.35, 1.35)).save(image)
        print(json.dumps(dict(pages=len(pdf), figures=figures, changed_pages=changed_pages,
                              rendered_pages=[str(p) for p in images])))
        return
    assert all(p.exists() for p in images)
    snapshot = Path('.archive/KGD-all-three-target-profiles-paper-snapshot-20261210-r2')
    out = E / 'KGD-all-three-target-profiles-r2-manuscript.json'
    assert not snapshot.exists() and not out.exists()
    paths = list(dict.fromkeys([*map(Path, prior['bindings']), prior_path, predecessor / 'snapshot-manifest.json',
                               Path(__file__), *new_paths, *reports, artifact, Path(render['artifacts'][1]),
                               Path('validation/reference_model/wilson_landis/render_kgd_target_profiles_paper_r1.py'),
                               Path('.agent-runtime/KGD-all-three-target-profiles-paper-r1-build.log'), *images]))
    copied = []
    for path in paths:
        target = snapshot / path.resolve().relative_to(Path.cwd().resolve())
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        assert sha(path) == sha(target)
        copied.append(dict(original=str(path), archived=str(target), sha256=sha(path)))
    sm = snapshot / 'snapshot-manifest.json'
    sm.write_text(json.dumps(dict(scope='Immutable working manuscript with all three attained toughness profiles', files=copied), indent=2) + '\n')
    result = dict(prior, scope=__doc__, passed=True, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
                  figures=figures, figure_count=15, all_live_figure_bindings_verified=True,
                  available_target_lengths=[25.,50.,75.], missing_target_lengths=[],
                  target_profile_availability_by_regime={'toughness':[25.,50.,75.], 'viscosity':[25.]},
                  missing_profile_targets_by_regime={'toughness':[], 'viscosity':[50.,75.]},
                  manifest_availability_metadata_consistent=True,
                  superseded_nonpromoted_r1_manifest='validation/evidence/reference-model/KGD-all-three-target-profiles-r1-manuscript.json',
                  existing_figure_artifact_bytes_unchanged=False, all_figure_artifact_bytes_unchanged=False,
                  only_figure14_artifact_replaced=True, figures_1_to13_pages_pixel_identical=True,
                  existing_equation_numbers_preserved=True, all_figures_before_reference_list=True,
                  reference_list_first_page=reference_pages[0], qualified_coarse_saved_states=176,
                  qualified_coarse_intervals=175, qualified_coarse_endpoint=str(reports[1]),
                  coarse_endpoint=endpoint, qualified_fine_saved_states=18, fine_normalized_endpoint=.10502,
                  fine_last_newton_updates=31, fine_last_newton_residual=1.699545e-13,
                  new_single_water_input_reductions=reductions, all_three_toughness_target_profiles_available=True,
                  target_profile_measurements=render['measurements'], earlier89_state_prefix_exact=prefix,
                  rendered_pages_inspected=[str(p) for p in images], changed_pages=changed_pages,
                  changed_predecessor_bindings=changed, previous_manifest=str(prior_path), previous_manifest_historical=True,
                  predecessor_snapshot=str(predecessor), immutable_current_snapshot=str(snapshot),
                  scientific_acceptance_pending=True, full_KGD_agreement_verified=False,
                  physical_opening_range_verified=False,
                  bindings={str(p): sha(p) for p in [*paths, sm, snapshot / 'build/main.pdf']})
    assert result['available_target_lengths'] == render['available_target_lengths']
    assert result['missing_target_lengths'] == render['unavailable_target_lengths']
    assert result['target_profile_availability_by_regime']['toughness'] == result['available_target_lengths']
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(out)


def sha_pixels(page):
    import hashlib
    return hashlib.sha256(page.get_pixmap().samples).hexdigest()


if __name__ == '__main__':
    main()
