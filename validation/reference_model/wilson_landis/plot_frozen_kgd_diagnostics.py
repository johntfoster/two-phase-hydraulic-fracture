"""Render labeled KGD prefix diagnostics without changing manuscript bindings."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from kgd_reference import toughness_solution


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--toughness', required=True)
    parser.add_argument('--viscosity', required=True)
    args = parser.parse_args()
    root = Path('validation/evidence/reference-model')
    receipt = root / (args.name + '.json')
    folder = Path('build/reference-model/wilson-landis') / args.name
    assert not receipt.exists() and not folder.exists()
    folder.mkdir()
    pdf = folder / 'kgd-prefix-diagnostics.pdf'
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    bindings = {str(Path(__file__)): sha(__file__)}
    with PdfPages(pdf) as pages:
        for regime in ['toughness', 'viscosity']:
            source = root / (getattr(args, regime) + '.json')
            d = json.loads(source.read_text())
            assert d['passed'] and not d['KGD_agreement_verified']
            for path, digest in d['bindings'].items():
                assert sha(path) == digest, path
            capture = json.loads(Path(d['capture']).read_text())
            history = Path(capture['packet']).parent / 'named-observables.csv'
            assert sha(history) == capture['bindings'][str(history)]
            rows = np.genfromtxt(history, delimiter=',', names=True)
            volume = rows['comparison_injected_volume']
            p = d['parameters']
            fig, axes = plt.subplots(2, 2, figsize=(11, 8.5), layout='constrained')
            ax = axes[0, 0]
            ax.plot(volume, rows['inlet_pressure_over_sigma0'], label='Solved prefix')
            if regime == 'toughness':
                ref = toughness_solution(volume * p['opening_scale'] * p['ell0']**2, p)
                ax.plot(volume, ref['pressure'], 'k--', label='Impermeable inviscid KGD')
            ax.set(title='(a) Inlet pressure history', xlabel=r'$V/(\eta\ell_0^2)$', ylabel=r'$p/\sigma_0$')
            ax.legend(fontsize=8)
            ax = axes[0, 1]
            for trace in d['upper_reference_height_traces']:
                ax.plot(trace['reference_x'], trace['upper_increment_over_eta'],
                        label=f"Reference height {trace['reference_height']:g}")
            if d['toughness_reference']:
                ref = d['toughness_reference']
                ax.plot(ref['reference_x'], ref['upper_surface_displacement_over_eta'],
                        'k--', label='KGD upper crack surface')
            ax.set(xlim=(0, 15), title='(b) Upper displacement increment at final stage',
                   xlabel=r'$X/\ell_0$', ylabel=r'$\Delta u_y/(\eta\ell_0)$')
            ax.legend(fontsize=7)
            ax = axes[1, 0]
            for trace in d['upper_reference_height_traces']:
                ax.plot(trace['reference_x'], trace['pressure_over_sigma0'],
                        label=f"Reference height {trace['reference_height']:g}")
            ax.set(xlim=(0, 15), title='(c) Final pressure along reference-height traces',
                   xlabel=r'$X/\ell_0$', ylabel=r'$p/\sigma_0$')
            ax.legend(fontsize=8)
            ax = axes[1, 1]
            regions = d['fixed_initial_damage_region_inventory']
            values = [100 * v['fraction_of_injected_quarter_volume'] for v in regions.values()]
            bars = ax.bar(['Initially intact', 'Initially damaged', 'Transition'], values)
            ax.bar_label(bars, fmt='%.3f%%', fontsize=9)
            ax.axhline(0, color='black', linewidth=.5)
            ax.set(ylim=(-5, 110), title='(d) Signed inventory increase / injected volume', ylabel='Percent')
            fig.suptitle(f"KGD {regime} diagnostic prefix: V/(eta ell0²)={volume[-1]:.5f}\n"
                         'Partial solved history; benchmark agreement remains unverified', fontsize=13)
            fig.supxlabel('Reference-height traces do not identify physical crack surfaces. '
                          'Initial-damage cell sets do not measure crack volume.\n'
                          'Finite material; explicit zero damaged-grain compliance; published flow correction.', fontsize=8)
            pages.savefig(fig)
            png = folder / (regime + '.png')
            fig.savefig(png, dpi=140)
            plt.close(fig)
            for path in [source, history, png]:
                bindings[str(path)] = sha(path)
    bindings[str(pdf)] = sha(pdf)
    result = dict(render_completed=True, scope=__doc__, artifact=str(pdf), pages=2,
                  manuscript_bindings_changed=False, KGD_agreement_verified=False, bindings=bindings)
    receipt.write_text(json.dumps(result, indent=2) + '\n')
    print(receipt, pdf, flush=True)


if __name__ == '__main__':
    main()
