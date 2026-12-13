"""Bind the first qualified KGD profile and all canonical figure placements."""
from pathlib import Path
import hashlib
import json
import re
import fitz


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    prior_path = evidence/'KGD-first-mesh-comparison-r1-manuscript.json'
    prior = json.loads(prior_path.read_text())
    output = evidence/'KGD-first-target-profile-r1-manuscript.json'
    assert not output.exists()
    archive = Path('.archive/KGD-first-target-paper-predecessor-20261208-r1')
    assert sha(archive/'build/main.pdf') == prior['manuscript_sha256']
    assert sha(archive/prior_path) == sha(prior_path)
    case = 'KGD-constraint-profile-range-mpi4-t0p51002-r2'
    names = [case+'-constraint-audits-r3-execution',
             case+'-WL-figure7-target-profiles-r1',
             case+'-constraint-qualified-profiles-r1',
             case+'-constraint-qualified-observables-r1',
             'KGD-enrichment-cancellation-controls-r1',
             'KGD-target25-native-readback-r1']
    dependencies = [evidence/(name+'.json') for name in names]
    records = []
    for path in dependencies:
        record = json.loads(path.read_text())
        for source, digest in record['bindings'].items():
            assert sha(source) == digest, source
        records.append(record)
    summary, render, profiles, observables, controls, replay = records
    assert summary['passed'] and len(summary['stages']) == 6
    assert controls['passed'] and replay['exact_native_replay_verified']
    assert render['render_completed'] and render['available_target_lengths'] == [25.]
    assert render['unavailable_target_lengths'] == [50., 75.]
    pdf = fitz.open('build/main.pdf')
    aux = Path('build/main.aux').read_text()
    recorder = Path('build/main.fls').read_text()
    figures = []
    for old in prior['figures']:
        assert sha(old['artifact']) == old['sha256']
        figures.append(dict(old))
    figures.append(dict(label='fig:kgd-first-target-profile',
        artifact=render['artifacts'][0], sha256=sha(render['artifacts'][0])))
    for figure in figures:
        match = re.search(r'\\newlabel\{'+re.escape(figure['label'])+r'\}\{\{(\d+)\}\{(\d+)\}', aux)
        assert match, figure['label']
        number, page = map(int, match.groups())
        if 'figure' in figure:
            assert number == figure['figure']
        figure.update(figure=number, page=page)
        assert re.search(r'Figure\s+'+str(number)+':', pdf[page-1].get_text())
        assert figure['artifact'] in recorder
    page = figures[-1]['page']
    assert '7.23%' in pdf[page-1].get_text()
    assert 'First attained KGD profile' in pdf[page-2].get_text()
    log = Path('build/main.log').read_text()
    assert not any(s in log for s in ['Undefined control sequence', 'Fatal error', 'Overfull'])
    assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)', log)
    run = json.loads((evidence/(case+'.json')).read_text())
    deck = Path(run['command'][run['command'].index('-i')+1])
    material = Path(run['parameters']['app']).resolve().parent/'src/materials/ADReferenceDamageEnergy.C'
    assert 'gas_saturation' not in deck.read_text()
    assert 'saturation_enrichment' not in deck.read_text()
    assert 'addCoupledVar("gas_saturation", 0,' in material.read_text()
    assert 'addCoupledVar("saturation_enrichment", 0,' in material.read_text()
    images = [Path(f'build/KGD-first-target-paper-r1/page-{p}.png') for p in [page-1, page]]
    assert all(p.exists() for p in images)
    paths = [Path(__file__), Path('sections/kgd_onset_window_checks.tex'),
        Path('main.tex'), Path('defs.tex'), Path('all.bib'),
        Path('build/main.pdf'), Path('build/main.aux'), Path('build/main.log'),
        Path('build/main.fls'), Path('.agent-runtime/KGD-first-target-paper-r1-build.log'),
        archive/'archive-manifest.json', archive/prior_path,
        deck, material, *dependencies, *images,
        *[Path(f['artifact']) for f in figures]]
    result = dict(passed=True, scope=__doc__, pages=len(pdf),
        manuscript_sha256=sha('build/main.pdf'), figure_count=len(figures),
        distinct_pdfs=len({f['artifact'] for f in figures}), figures=figures,
        first_target_all_six_physical_checks_passed=True,
        previous_figure_artifacts_unchanged=True,
        rendered_pages_inspected=[str(p) for p in images],
        single_water_input_reduction=dict(gas_saturation=0, water_saturation=1,
            saturation_gradients_and_jumps=0, entropy_saturation_diffusion_contribution=0,
            scope='Constant coupled-variable defaults, checked in the frozen material and actual input; no active two-fluid transport claim'),
        previous_manifest=str(prior_path), previous_manifest_historical=True,
        previous_manifest_source_archive=str(archive),
        temporal_flux_gate_passed=False, spatial_convergence_verified=False,
        full_KGD_agreement_verified=False, physical_opening_range_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
