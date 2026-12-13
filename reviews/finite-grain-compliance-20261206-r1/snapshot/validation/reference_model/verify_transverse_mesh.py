"""Geometry/source controls for future physical-opening refinement meshes.

Authority: GOAL item 9, ct-reference-mass and ct-flow-reference-weak.
These are manufactured geometry controls, not coupled propagation evidence.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np

from transverse_mesh import write_mesh, reference_shapes

sys.path.insert(0,str(Path(__file__).parent/'wilson_landis'))
from opening_geometry import mesh_section


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True); args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    base = Path('build/reference-model')/args.name
    assert not output.exists() and not base.exists(); base.mkdir(parents=True)
    records = []; paths = [Path(__file__),Path(__file__).with_name('transverse_mesh.py'),
        Path(__file__).parent/'wilson_landis/opening_geometry.py',
        Path(__file__).parent/'wilson_landis/circular_mesh.py']
    nodes,weights = np.polynomial.legendre.leggauss(3)
    for inner in [84,168,336]:
        path = base/f'normal{inner}.msh'
        mesh = write_mesh(path,inner_cells=inner); paths.append(path)
        points = mesh['points']; cells = points[mesh['cells']]
        area = source = 0.; minimum = np.inf; error_q2 = error_q1 = 0.
        for X in cells:
            x,y = X.T
            field = x*x+.3*x*y+.2*y*y
            bilinear = x[:4]*y[:4]+.3*x[:4]-.1*y[:4]
            for xi,wx in zip(nodes,weights):
                for eta,wy in zip(nodes,weights):
                    N,G,P,B,det = reference_shapes(X,xi,eta)
                    position = N@X; a,b = position
                    error_q2 = max(error_q2,float(np.max(abs(G.T@field-[2*a+.3*b,.3*a+.4*b]))))
                    error_q1 = max(error_q1,float(np.max(abs(B.T@bilinear-[b+.3,a-.1]))))
                    minimum = min(minimum,det); area += wx*wy*det
                    z = (position-3)/.75
                    if np.max(abs(z)) < 1:
                        source += wx*wy*det*225/(256*.75**2)*np.prod((1-z*z)**2)
        assert minimum > 0 and abs(area-36) < 5e-11
        assert error_q2 < 5e-10 and error_q1 < 5e-10
        assert abs(source-1) < 1e-12
        # Prescribed section width is an analytic geometry control only.
        # Affine stretch/rotation does not create a displacement-jump opening.
        sections = []
        for angle in [0.,np.pi/6]:
            rotation = np.array([[np.cos(angle),-np.sin(angle)],
                                 [np.sin(angle),np.cos(angle)]])
            mapping = rotation@np.diag([1.,1.1])
            current = (cells-3)@mapping.T+3
            origin = np.array([.375,0.])@mapping.T+3
            normal = rotation@np.array([0.,1.])
            geometry = mesh_section(current,origin,normal,[-.04,.04])
            expected = .08/(1.1*mesh['core_reference_spacing'])
            assert abs(geometry['effective_current_elements']-expected) < 1e-8
            sections.append(dict(angle=float(angle),prescribed_section_width=.08,
                intersecting_cells=geometry['intersecting_cells'],
                effective_current_elements=geometry['effective_current_elements'],
                maximum_current_chord=geometry['current_spacing_maximum']))
        records.append(dict(inner_cells_per_half=inner,nx=mesh['nx'],ny=mesh['ny'],
            elements=len(cells),nodes=len(points),minimum_sampled_reference_determinant=minimum,
            reference_area=area,normalized_source_integral=source,
            maximum_Q2_gradient_defect=error_q2,maximum_Q1_gradient_defect=error_q1,
            manufactured_current_sections=sections))
    output.write_text(json.dumps(dict(scope=__doc__,geometry_and_source_controls_passed=True,
        records=records,prescribed_section_width_is_not_measured_fracture_opening=True,
        coupled_field_auditors_ready=False,coupled_propagation_verified=False,
        physical_viscosity_opening_range_established=False,opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output,[(r['elements'],r['manufactured_current_sections'][0]['effective_current_elements']) for r in records])


if __name__ == '__main__':
    main()
