"""Check graded restrictions against affine and quadratic current maps.

Known full-chord formulas, nested parent edges and an intentionally coarse
negative control qualify the geometry; no fluid-flow claim is made.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from graded_opening_mesh import graded_axis, bisect, restrict_current_grid
from nested_opening_mesh import LOCAL, write_grid
from conditioned_opening_geometry import mesh_section


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    root = Path('build/reference-model')/args.name
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not root.exists() and not output.exists(); root.mkdir()
    reference = np.asarray(LOCAL, float)[None, :, :]
    x = np.array([-1., 0., 1.]); old_y = np.array([-1., 1.])
    y = graded_axis(old_y, 0., .06, .005)
    records = []
    for curvature, stretch in [(0., 2.), (.15, 1.)]:
        def exact(points):
            a, b = points[..., 0], points[..., 1]
            return np.stack([a+.05*b*b, .3+stretch*b+curvature*b*b], axis=-1)
        current = exact(reference)
        for axis in [y, bisect(y)]:
            child = restrict_current_grid(reference, current, x, axis)
            local = np.asarray(LOCAL)
            direct = []
            for lo, hi in zip(axis[:-1], axis[1:]):
                for left, right in zip(x[:-1], x[1:]):
                    points = np.array([(left+right)/2, (lo+hi)/2])+local*np.array([right-left, hi-lo])/2
                    direct.append(exact(points))
            error = float(np.max(abs(child-np.asarray(direct))))
            assert error < 8e-15
            g = mesh_section(child, [0., .3], [0., 1.], [-.04, .04])
            positions = stretch*axis+curvature*axis*axis
            selected = (positions[:-1] < .04-1e-13)&(positions[1:] > -.04+1e-13)
            expected = .08/float(np.diff(positions)[selected].max())
            assert abs(g['effective_current_elements']-expected) < 2e-9
            assert g['effective_current_elements'] >= 8-1e-9
            records.append(dict(curvature=curvature, normal_cells=len(axis)-1,
                map_error=error, predicted_count=g['effective_current_elements'], exact_count=expected))
        coarse = mesh_section(current, [0., .3], [0., 1.], [-.04, .04])
        assert coarse['effective_current_elements'] < 1
    parents = np.array([0., 1.2, 2.25, 2.9, 3., 3.1, 3.75, 4.8, 6.])
    axis = graded_axis(parents, 3., .0004, .000025)
    assert np.all(np.isin(parents, axis)) and np.min(np.diff(axis)) > 1e-8
    mesh = root/'edge-preserving.msh'; cells = write_grid(mesh, np.array([0., 2.25, 3.75, 6.]), axis)
    assert cells == 3*(len(axis)-1)
    paths = [Path(__file__), Path(__file__).with_name('graded_opening_mesh.py'),
             Path(__file__).with_name('nested_opening_mesh.py'),
             Path(__file__).with_name('conditioned_opening_geometry.py'),
             Path(__file__).parent/'wilson_landis/circular_mesh.py',
             Path(__file__).parent/'wilson_landis/opening_geometry.py', mesh]
    result = dict(passed=True, scope=__doc__, records=records,
        coarse_negative_control_rejected=True, all_parent_edges_preserved=True,
        physical_opening_resolution_verified=False,
        bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, flush=True)


if __name__ == '__main__': main()
