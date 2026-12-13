"""Independent impermeable, inviscid KGD reference for Figures 6(a–c) and 7.

V is the injected full-crack volume per unit out-of-plane height. This is an
elastic fracture reference, not a replacement constitutive model in MOOSE.
"""
from pathlib import Path
import hashlib, json
import numpy as np
from scipy.integrate import quad
from kgd import parameters


def toughness_solution(volume, p=None):
    p = parameters('toughness') if p is None else p
    volume = np.asarray(volume)
    Eprime, KIc, a0 = p['Eprime'], p['KIc'], p['initial_half_length']
    a = np.maximum(a0, (Eprime*volume/(2*np.sqrt(np.pi)*KIc))**(2/3))
    pressure = Eprime*volume/(2*np.pi*a*a)
    opening = 4*pressure*a/Eprime
    return dict(length=a, pressure=pressure/p['sigma0'], opening=opening)


def main():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    p = parameters('toughness')
    Vc = 2*np.sqrt(np.pi)*p['KIc']*p['initial_half_length']**1.5/p['Eprime']
    checks = []
    for V in (.01, .1, 1., 3.5):
        s = toughness_solution(V, p)
        a, pressure = float(s['length']), float(s['pressure'])*p['sigma0']
        measured_volume = quad(lambda x: 4*pressure*np.sqrt(a*a-x*x)/p['Eprime'],
                               -a, a, epsabs=1e-12)[0]
        volume_defect = abs(measured_volume-V)
        KI = pressure*np.sqrt(np.pi*a)
        assert volume_defect < 1e-10
        if V > Vc:
            assert abs(KI/p['KIc']-1) < 1e-12
            da = a*1e-5
            energy = lambda length: p['Eprime']*V*V/(4*np.pi*length*length)
            release = -(energy(a+da)-energy(a-da))/(4*da)
            assert abs(release/p['Gc']-1) < 1e-8
        else:
            assert KI < p['KIc']
        checks.append(dict(volume=V, length=a, pressure_over_sigma0=float(s['pressure']),
                           full_opening=float(s['opening']), volume_defect=volume_defect))
    volume = np.linspace(0, 3.5, 701)
    result = toughness_solution(volume, p)
    output = Path('build/reference-model/wilson-landis')
    target = output/'figure-06-toughness-reference-labeled.pdf'
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), layout='constrained')
    comparisons = []
    published = Path('references/data/wilson-landis-published-curves')
    for ax, key, ylabel, panel in zip(axes, ('pressure', 'opening', 'length'),
                                    ('$p/\\sigma_0$', '$w(0)/\\ell_0$', '$a/\\ell_0$'), 'abc'):
        source = published/f'fig6-toughness-{key}-8.csv'
        points = np.genfromtxt(source, delimiter=',', names=True)
        exact = toughness_solution(points['volume'], p)[key]
        # Exclude the unresolved initial crack/process-zone interval from
        # these reported propagation differences, retaining it in the plot.
        selected = points['volume'] >= .25
        error = np.abs(exact[selected]-points['value'][selected])
        comparisons.append(dict(quantity=key, comparison_volume_min=.25,
                                maximum_absolute_difference=float(error.max()),
                                maximum_relative_difference=float(np.max(error/np.abs(exact[selected]))),
                                published_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
        ax.plot(points['volume'], points['value'], label='Published phase-field curve', color='tab:blue')
        ax.plot(volume, result[key], 'k--', label='Independent inviscid LEFM reference')
        ax.set(xlabel='$V/\\ell_0^2$', ylabel=ylabel, title=f'Figure 6({panel}): toughness limit')
        ax.legend(fontsize=7)
    fig.suptitle('Wilson–Landis Figure 6(a–c): source-scale reference audit')
    fig.supxlabel('Caption: $\\sqrt{G_c/(E\\ell_0)}=0.001$. Analytic reference and published curves only; no new MOOSE propagation curve.', fontsize=8)
    fig.savefig(target)
    plt.close(fig)
    receipt = dict(scope='Independent inviscid elastic-fracture reference and published-curve scale audit; not new MOOSE figure agreement',
                   parameters=p, critical_volume=Vc, checks=checks,
                   published_curve_comparisons=comparisons,
                   artifact=str(target), artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                   source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path('validation/evidence/reference-model/kgd-toughness-reference.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('Verified independent volume, toughness and fixed-volume energy release; critical volume', Vc)


if __name__ == '__main__':
    main()
