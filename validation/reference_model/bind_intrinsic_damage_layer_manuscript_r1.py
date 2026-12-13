"""Bind the prescribed-damage operator verification without changing KGD evidence."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import fitz


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(2**20), b''):
            h.update(block)
    return h.hexdigest()


def checked(path):
    report = json.loads(Path(path).read_text())
    for source, digest in report.get('bindings', {}).items():
        assert sha(source) == digest, source
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered-pages-inspected', action='store_true')
    args = parser.parse_args()
    root = Path.cwd().resolve()
    evidence = Path('validation/evidence/reference-model')
    oldpath = evidence / 'KGD-through0p47-r1-manuscript.json'
    prior = json.loads(oldpath.read_text())
    predecessor = Path('.archive/intrinsic-damage-layer-paper-predecessor-20261211-r1')
    preservation = predecessor / 'snapshot-manifest.json'
    for row in json.loads(preservation.read_text())['files']:
        assert sha(row['archived']) == row['sha256']
    assert sha(oldpath) == sha(predecessor / oldpath)
    allowed = {'sections/reference_equations.tex', *['build/main.' + ext for ext in ['pdf', 'aux', 'log', 'fls']]}
    changed = []
    for path, digest in prior['bindings'].items():
        if sha(path) != digest:
            relative = str(Path(path).resolve().relative_to(root))
            assert relative in allowed, relative
            changed.append(relative)
    new = []
    for name in ['intrinsic-damage-layer-localization-r2',
                 'intrinsic-damage-layer-localization-r2-endpoint-scope-r1']:
        path = evidence / (name + '.json')
        report = checked(path)
        assert report['passed'] and not report['physical_opening_gate9_verified']
        new.extend([path, *map(Path, report['bindings'])])
    report = checked(evidence / 'intrinsic-damage-layer-localization-r2.json')
    assert len(report['cases']) == 6
    assert report['no_phase_mass_or_mechanical_system_solved']
    assert report['saturation_gradient_and_jump'] == report['entropy_stabilization_contribution'] == 0
    tex = Path('sections/prescribed_damage_flow_checks.tex').read_text()
    for row in report['cases']:
        assert row['passed']
        if row['normal_cells_per_delta'] == 16:
            for value in [row['reference_delta'], row['excess_flux_half_maximum_width'],
                          100 * row['relative_excess_flux_error'], 100 * row['relative_excess_profile_L2']]:
                assert f'{value:.6f}' in tex, value
    assert max(row['relative_weak_work_defect'] for row in report['cases']) < 3.8e-14
    aux = Path('build/main.aux').read_text()
    oldaux = (predecessor / 'build/main.aux').read_text()
    for label, number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}', oldaux):
        assert re.search(r'\\newlabel\{' + re.escape(label) + r'\}\{\{' + re.escape(number) + r'\}', aux), label
    for label in ['ode', 'work', 'length']:
        assert 'eq:prescribed-damage-flow-' + label in aux
    pdf = fitz.open('build/main.pdf')
    before = fitz.open(predecessor / 'build/main.pdf')
    pixel = lambda page: hashlib.sha256(page.get_pixmap().samples).hexdigest()
    assert all(pixel(before[i]) == pixel(pdf[i]) for i in range(77))
    figures = copy.deepcopy(prior['figures'])
    recorder = Path('build/main.fls').read_text()
    for row in figures:
        assert sha(row['artifact']) == row['sha256']
        assert row['artifact'] in recorder
        match = re.search(r'\\newlabel\{' + re.escape(row['label']) + r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match and int(match[1]) == row['figure'] and int(match[2]) == row['page']
        assert re.search(r'Figure\s+' + str(row['figure']) + ':', pdf[row['page']-1].get_text())
    log = Path('build/main.log').read_text()
    assert not any(token in log for token in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    refs = [i+1 for i, page in enumerate(pdf) if re.match(r'^References(?:\s|$)', page.get_text())]
    assert len(refs) == 1 and all(row['page'] < refs[0] for row in figures)
    changed_pages = [i+1 for i in range(len(pdf)) if i >= len(before) or pixel(before[i]) != pixel(pdf[i])]
    inspect = sorted({j for i in changed_pages for j in [i-1, i, i+1] if 1 <= j <= len(pdf)})
    folder = Path('build/intrinsic-damage-layer-paper-r1')
    images = [folder / f'page-{i}.png' for i in inspect]
    if not args.rendered_pages_inspected:
        folder.mkdir(exist_ok=False)
        for number, image in zip(inspect, images):
            pdf[number-1].get_pixmap(matrix=fitz.Matrix(1.35, 1.35)).save(image)
        print(json.dumps(dict(pages=len(pdf), changed_pages=changed_pages, images=list(map(str, images))), indent=2))
        return
    assert all(image.is_file() for image in images)
    new += [Path('sections/prescribed_damage_flow_checks.tex'), Path(__file__), preservation,
            Path('.agent-runtime/intrinsic-damage-layer-paper-r1-build.log')]
    paths = list(dict.fromkeys([*map(Path, prior['bindings']), oldpath, *new, *images]))
    snapshot = Path('.archive/intrinsic-damage-layer-paper-snapshot-20261211-r1')
    output = evidence / 'intrinsic-damage-layer-localization-r2-manuscript-r1.json'
    assert not output.exists() and not snapshot.exists()
    oldsnapshot = Path(prior['immutable_current_snapshot'])
    archived = []
    for path in paths:
        relative = path.resolve().relative_to(root)
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = sha(path)
        frozen = oldsnapshot / relative
        if target.exists():
            assert sha(target) == digest
        elif frozen.is_file() and sha(frozen) == digest:
            os.link(frozen, target)
        else:
            shutil.copy2(path, target)
        assert sha(target) == digest
        archived.append(dict(original=str(path), archived=str(target), sha256=digest))
    frozenmanifest = snapshot / 'snapshot-manifest.json'
    frozenmanifest.write_text(json.dumps(dict(scope=__doc__, files=archived), indent=2) + '\n')
    result = copy.deepcopy(prior)
    result.update(scope=__doc__, passed=True, pages=len(pdf), manuscript_sha256=sha('build/main.pdf'),
        figures=figures, all_figure_artifacts_unchanged=True, replaced_live_figure_numbers=[],
        existing_equation_numbers_preserved=True, pages_1_to77_pixel_identical=True,
        previous_manifest=str(oldpath), previous_manifest_historical=True,
        predecessor_snapshot=str(predecessor), immutable_current_snapshot=str(snapshot),
        changed_predecessor_bindings=changed, changed_pages=changed_pages,
        reference_list_first_page=refs[0], rendered_pages_inspected=list(map(str, images)),
        fixed_state_intrinsic_operator_verified=True, fixed_state_cases=6,
        physical_opening_range_verified=False, physical_pressure_coupling_verified=False,
        full_KGD_agreement_verified=False, full_mesh_time_convergence_verified=False,
        scientific_acceptance_pending=True,
        bindings={str(path):sha(path) for path in [*paths, frozenmanifest, snapshot/'build/main.pdf']})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, len(result['bindings']), 'bindings')


if __name__ == '__main__':
    main()
