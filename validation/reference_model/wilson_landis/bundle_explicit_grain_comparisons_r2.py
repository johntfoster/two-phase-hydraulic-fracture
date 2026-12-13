"""Bundle fresh one-solid, explicit-compliance comparisons with their limits."""
from pathlib import Path
import hashlib
import json
import subprocess
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    evidence = Path('validation/evidence/reference-model')
    root = Path('build/reference-model/wilson-landis')
    name = 'explicit-grain-WL-current-comparison-r2'
    output = root / (name + '.pdf')
    receipt = evidence / (name + '.json')
    assert not output.exists() and not receipt.exists()
    specifications = [
        'explicit-grain-WL-figures02-03-labeled-r1',
        'explicit-grain-WL-figure04-explicit-labeled-r2',
        'explicit-grain-WL-figure04-diffuse-labeled-r2',
        'explicit-grain-WL-reservoir-shear-group-comparison-r3']
    digest = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    inputs = []
    for stem in specifications:
        source = evidence / (stem + '.json')
        data = json.loads(source.read_text())
        pdf = root / (stem + '.pdf')
        bindings = data.get('bindings', data.get('source_sha256', {}))
        for path, expected in bindings.items():
            assert digest(path) == expected, path
        expected = bindings.get(str(pdf), data.get('artifact_sha256'))
        assert expected and digest(pdf) == expected, pdf
        inputs.append(dict(pdf=str(pdf), pdf_sha256=expected,
                           receipt=str(source), receipt_sha256=digest(source)))

    cover = root / (name + '-scope.pdf')
    assert not cover.exists()
    fig = plt.figure(figsize=(8.27, 11.69))
    ax = fig.add_axes([.08, .06, .84, .88]); ax.axis('off')
    y = .98

    def paragraph(value, size=11, bold=False):
        nonlocal y
        lines = textwrap.wrap(value, width=80 if size <= 11 else 58)
        ax.text(0, y, '\n'.join(lines), va='top', fontsize=size,
                fontweight='bold' if bold else 'normal', linespacing=1.4)
        y -= len(lines) * (.022 if size <= 11 else .029) + .025

    paragraph('Wilson–Landis: current one-solid comparisons', 17, True)
    paragraph('Figures 2–4 only; verification remains incomplete', 12, True)
    paragraph('These fresh calculations use the current finite-deformation material '
              'with explicit zero fully damaged grain compliance. Matched flow '
              'tests retain the named Wilson–Landis flux-gradient option and its '
              'printed bulk term. Physical crack studies use finite mineral '
              'compliance and intrinsic Newtonian shear and require separate evidence.')
    paragraph('Figure 2: fixed-state strip velocity profiles. The source profiles '
              'are not recovered; maximum peak-normalized differences are about '
              '0.810 for the closed channel and 0.120 for the open channel. '
              'The chosen cutoff and other source assumptions are stated on the plots.')
    paragraph('Figure 3: fixed-state strip conductance. All 72 nonzero-aperture '
              'samples overlap the digitized source half-stroke intervals. This '
              'does not establish coupled fracture or mesh convergence. These '
              'prescribed-state operator tests do not solve a saturation balance.')
    paragraph('Figure 4(c,d), explicit surface: three space/time levels pass '
              'independent mass audits. Finest maximum normalized source-curve '
              'differences are 0.001685 for settlement and 0.002796 for pressure.')
    paragraph('Figure 4(c,d), diffuse surface: four controls pass mass audits. '
              'Finest maximum normalized source differences are 0.006157 and '
              '0.012918. Consecutive solution changes decrease while differences '
              'from the source increase. Exact source recovery is not established. '
              'Separate temporal changes are 0.001457/0.004692; spatial changes are '
              '0.00008935/0.000007170. Scaling viscosity and permeability together '
              'by 1e-4 changes settlement by 0.001427 and pressure by 1.271e-6 '
              'at 400 cells and 80 steps. The final page includes the full early-time window.')
    paragraph('Consolidation solves use EG pressure and quadratic motion. '
              'Compressible water matches the listed effective Biot parameters; '
              'the source caption states incompressible water. The diffuse '
              'reservoir has an additional, tested constant-motion extension. '
              'These assumptions remain part of the comparison.')
    paragraph('Figures 1 and 10 are geometric illustrations. Fresh matched '
              'results for Figures 5–9 and 11, complete KGD profiles and the '
              'pressure/injection range remain outstanding. This PDF makes no '
              'claim of completing those figures or the physical water and '
              'capillary gas–water propagation studies.')
    assert y > 0, y
    fig.savefig(cover); plt.close(fig)
    subprocess.run(['pdfunite', str(cover), *[row['pdf'] for row in inputs],
                    str(output)], check=True)
    result = dict(scope=__doc__, inputs=inputs, output=str(output),
                  output_sha256=digest(output), cover=str(cover),
                  cover_sha256=digest(cover), driver_sha256=digest(__file__),
                  complete_Wilson_Landis_recovery=False,
                  physical_propagating_flow_verified=False)
    receipt.write_text(json.dumps(result, indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
