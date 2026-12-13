"""Verify equal opening volume for two fixed crack/localization patterns."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_fracture_transport import shapes
from orientation import generate


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def mesh_arrays(path):
    lines = path.read_text().splitlines()
    i = lines.index('$Nodes')
    nodes = {int(row[0]):[float(row[1]), float(row[2])]
             for row in (line.split() for line in lines[i+2:i+2+int(lines[i+1])])}
    i = lines.index('$Elements')
    quads = []
    for line in lines[i+2:i+2+int(lines[i+1])]:
        row = list(map(int, line.split()))
        if row[1] == 3:
            quads.append([nodes[j] for j in row[3+row[2]:]])
    return np.array(quads)


def main():
    output = Path('validation/evidence/reference-model/orientation-localization-volume-verification.json')
    assert not output.exists()
    runtime = Path('.agent-runtime/research/orientation-localization-volume')
    runtime.mkdir(exist_ok=True)
    records, bindings = [], {}
    nodes, weights = np.polynomial.legendre.leggauss(2)
    for p, q, repeat in [(1, 0, 96), (2, 1, 48), (1, 1, 68)]:
        for centered in [False, True]:
            path = runtime/f'p{p}q{q}-node{int(centered)}.i'
            data = generate(path, p, q, .01024, .25, 4., repeat, 4., True, node_centered=centered)
            xy = mesh_arrays(path.with_suffix('.msh'))
            uy = np.where(xy[:, :, 1] > 0, .01024/2, -.01024/2)
            if centered:
                uy[xy[:, :, 1] == 0] = 0.
            lower, upper = data['fully_damaged_band']
            band = np.all((xy[:, :, 1] >= lower-1e-12)&(xy[:, :, 1] <= upper+1e-12), axis=1)
            total = in_band = 0.
            minimum_J = np.inf
            for x, wx in zip(nodes, weights):
                for y, wy in zip(nodes, weights):
                    _, _, _, G = shapes(x, y, 2.)
                    reference = np.einsum('eni,nj->eij', xy, G)
                    gradient = np.einsum('en,enj->ej', uy, np.einsum('ni,eij->enj', G, np.linalg.inv(reference)))
                    J = 1+gradient[:, 1]
                    minimum_J = min(minimum_J, float(J.min()))
                    volume_change = wx*wy*np.linalg.det(reference)*(J-1)
                    total += volume_change.sum()
                    in_band += volume_change[band].sum()
            np.testing.assert_allclose([total/data['length'], in_band/data['length']], .01024, rtol=0, atol=3e-14)
            assert minimum_J > 0
            records.append(dict(p=p, q=q, node_centered=centered, cells=len(xy),
                fully_damaged_cells=int(band.sum()), fully_damaged_band=data['fully_damaged_band'],
                total_volume_equivalent_opening=float(total/data['length']),
                band_volume_equivalent_opening=float(in_band/data['length']),
                minimum_sampled_J=minimum_J))
            for file in [path, path.with_suffix('.msh')]:
                bindings[str(file)] = digest(file)
    output.write_text(json.dumps(dict(scope='Pure geometry: divergence-theorem opening volume and positive sampled Jacobians; no flow, mechanical equilibrium or source-geometry identification claim',
        records=records, source_sha256=bindings, driver_sha256=digest(__file__)), indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
