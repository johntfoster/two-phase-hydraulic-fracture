"""Bundle verified comparison artifacts with an explicit incomplete scope.

This is a new local review copy, not a rerun or a canonical manuscript edit.
Preserve all source figures and the previous comparison bundle byte for byte.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    result = json.loads(Path(path).read_text())
    for source, digest in result.get('bindings', result.get('source_sha256', {})).items():
        assert sha(source) == digest, source
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    out = E / (a.name + '.json')
    pdf = B / (a.name + '.pdf')
    cover = B / (a.name + '-scope.pdf')
    assert not any(p.exists() for p in (out, pdf, cover))
    predecessor = E / 'explicit-grain-WL-current-comparison-r2.json'
    old = checked(predecessor)
    assert sha(old['output']) == old['output_sha256']
    inputs = []
    labels = [
        'Figures 2 and 3: prescribed channel profiles and conductance',
        'Figure 4(c,d): explicit-surface consolidation',
        'Figure 4(c,d): diffuse-surface consolidation',
        'Figure 4(c,d): coefficient sensitivity',
        'Figure 6: toughness history and related trace diagnostics',
        'Figure 7: attained targets 25/50; target 75 unavailable',
        'Figure 6(d): viscosity-regime pressure comparison']
    for row, label in zip(old['inputs'], labels[:4]):
        receipt = Path(row['receipt'])
        assert sha(receipt) == row['receipt_sha256']
        checked(receipt)
        assert sha(row['pdf']) == row['pdf_sha256']
        inputs.append(dict(**row, label=label))
    names = [
        'KGD-constraint-profile-range-mpi4-t1p31002-r3-constraint-qualified-labeled-progress-r1',
        'KGD-constraint-profile-range-mpi4-t1p31002-r3-WL-figure7-target-profiles-r1',
        'KGD-viscosity-unclipped-pressure-through0p51002-r1']
    data = []
    for name, label in zip(names, labels[4:]):
        receipt = E / (name + '.json')
        result = checked(receipt)
        artifact = B / (name + '.pdf')
        assert str(artifact) in result['artifacts']
        assert result['bindings'][str(artifact)] == sha(artifact)
        inputs.append(dict(pdf=str(artifact), pdf_sha256=sha(artifact),
                           receipt=str(receipt), receipt_sha256=sha(receipt), label=label))
        data.append(result)
    history, profiles, viscosity = data
    assert history['all_six_physical_checks_passed']
    assert profiles['available_target_lengths'] == [25., 50.]
    assert profiles['unavailable_target_lengths'] == [75.]
    assert not profiles['physical_crack_surfaces_identified']
    assert viscosity['all_six_physical_checks_passed']
    last = viscosity['unclipped_saved_states'][-1]
    assert abs(last['volume'] - .51002) < 1e-12
    page = 2
    for row in inputs:
        info = subprocess.run(['pdfinfo', row['pdf']], capture_output=True,
                              text=True, check=True).stdout
        pages = int(next(line.split(':', 1)[1] for line in info.splitlines()
                         if line.startswith('Pages:')))
        row.update(first_page=page, last_page=page + pages - 1, pages=pages)
        page += pages
    fig = plt.figure(figsize=(8.27, 11.69))
    ax = fig.add_axes([.075, .045, .85, .91])
    ax.axis('off')
    y = .99

    def paragraph(value, size=10.5, bold=False, width=91):
        nonlocal y
        lines = textwrap.wrap(value, width=width)
        ax.text(0, y, '\n'.join(lines), va='top', fontsize=size,
                fontweight='bold' if bold else 'normal', linespacing=1.35)
        y -= len(lines) * (.022 if size <= 11 else .03) + .018

    paragraph('Wilson–Landis: labeled comparison checkpoint', 16, True, 55)
    paragraph('9 December 2026 — validation remains incomplete', 11, True)
    paragraph('Figure numbers below refer to Wilson–Landis (2016). These pages reuse '
              'verified plotted results; they are not new simulations. The canonical '
              'manuscript and original artifacts are unchanged.')
    for row in inputs:
        pages = str(row['first_page']) if row['pages'] == 1 else f"{row['first_page']}–{row['last_page']}"
        paragraph(f"PDF page {pages}: {row['label']}", 10, width=94)
    paragraph('The matched calculations retain the finite-deformation material, '
              'explicit zero fully damaged grain compliance and the named published '
              'flow correction. Physical-viscosity water and capillary gas–water '
              'propagation require separate verification.')
    paragraph('KGD: two target profiles are available, with approximately 6–7% '
              'displacement-trace differences. Target 75 is missing. Fixed reference-height '
              'traces do not identify physical crack surfaces. The coarse histories '
              'do not establish mesh or timestep convergence.')
    paragraph(f"At normalized injected volume {last['volume']:.5f}, viscosity-regime "
              f"pressure is {last['computed_pressure_over_sigma0']:.6f}, versus published "
              f"stroke midpoint {last['source_midpoint']:.6f}: "
              f"{100*last['relative_midpoint_difference']:+.2f}%. Its excess above the "
              f"upper stroke is {100*last['relative_excess_above_upper_stroke']:.2f}%. "
              'The stroke is not a statistical confidence interval.')
    paragraph('Consolidation uses compressible water to match the listed Biot parameters; '
              'the source caption states incompressible water. The diffuse reservoir '
              'also has a tested constant-motion extension. Prescribed channel fields '
              'do not solve a saturation balance. Recovery of all eleven source figures '
              'and the physical-opening resolution gates remains unproven.')
    assert y > .025, y
    fig.savefig(cover)
    plt.close(fig)
    subprocess.run(['pdfunite', str(cover), *[row['pdf'] for row in inputs], str(pdf)],
                   check=True)
    for row in inputs:
        assert sha(row['pdf']) == row['pdf_sha256']
    paths = [Path(__file__), predecessor, Path(old['output']), cover, pdf,
             *[Path(row['receipt']) for row in inputs],
             *[Path(row['pdf']) for row in inputs]]
    record = dict(scope=__doc__, bundle_completed=True, inputs=inputs,
        output=str(pdf), pages=page-1, cover=str(cover),
        figure_numbers_are_source_figure_numbers=True,
        source_artifacts_byte_unchanged=True, original_comparison_preserved=True,
        new_physical_solve=False, canonical_manuscript_changed=False,
        visually_inspected=False, full_Wilson_Landis_recovery_verified=False,
        physical_opening_resolution_verified=False,
        bindings={str(p): sha(p) for p in paths})
    out.write_text(json.dumps(record, indent=2) + '\n')
    print(out, pdf, 'pages', record['pages'])


if __name__ == '__main__':
    main()
