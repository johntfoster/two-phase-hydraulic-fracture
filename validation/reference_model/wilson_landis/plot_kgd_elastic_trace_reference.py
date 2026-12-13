"""Render the qualified analytical sampling-height control, separately from MOOSE figures."""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from kgd_elastic_trace_reference import fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', required=True)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source = Path('validation/evidence/reference-model')/(a.reference+'.json')
    ref = json.loads(source.read_text()); assert ref['passed']
    for path, digest in ref['bindings'].items(): assert sha(path) == digest, path
    folder = Path('build/reference-model/wilson-landis')/a.name
    receipt = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not folder.exists() and not receipt.exists(); folder.mkdir()
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 8), layout='constrained')
    xx = np.linspace(0, 1.2, 601)
    for ax, length, panel in zip(axes.flat, [5., 25., 50., 75.], 'abcd'):
        ax.plot(xx, np.sqrt(np.maximum(1-xx*xx, 0)), 'k--', label='Upper crack surface: Y=0')
        for height in [.5, 1., 2., 4.]:
            value = fields(xx*length, height, length, 1., 1., .25)['uy']/(2*length)
            ax.plot(xx, value, label=f'Reference height Y/ell0={height:g}')
        ax.set(xlabel='X/a', ylabel="uy / (2 p a / E')", xlim=(0, 1.2), ylim=(0, 1.05),
               title=f'({panel}) Half-length a/ell0={length:g}')
        ax.axvline(1, color='grey', lw=.5)
        ax.legend(fontsize=7)
    fig.suptitle('KGD elastic reference: sampling height changes the displacement profile')
    fig.supxlabel('Uniform pressure; sharp crack; infinite-domain isotropic plane strain; nu=0.25.\n'
                  'Analytical control only. These curves do not identify sides or verify propagation in the diffuse finite-deformation model.', fontsize=8)
    pdf = folder/'kgd-elastic-sampling-height.pdf'; png = folder/'kgd-elastic-sampling-height.png'
    fig.savefig(pdf); fig.savefig(png, dpi=140); plt.close(fig)
    receipt.write_text(json.dumps(dict(scope=__doc__,render_completed=True,qualified_reference=str(source),
        artifact=str(pdf),pages=1,manuscript_bindings_changed=False,KGD_model_agreement_verified=False,
        bindings={str(p):sha(p) for p in [Path(__file__),source,Path(__file__).with_name('kgd_elastic_trace_reference.py'),pdf,png]}),indent=2)+'\n')
    print(receipt, pdf, flush=True)


if __name__ == '__main__': main()
