"""Check circular crack-mesh geometry before any compiled field calculation."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from rectangular_circular_mesh import quarter_disk
from circular_mesh import metrics


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.exists()
    runtime.mkdir(parents=True)
    records, bindings = [], {}
    for a,h in [(5.,1.),(5.,.5),(10.,.5),(10.,.2)]:
        width, height, radius = a+4., 4., 30.
        nx, ny = round(width/h), round(height/h)
        path = runtime/f'a{a:g}-h{h:g}.msh'
        points, cells, boundary = quarter_disk(path,width,height,radius,nx,ny,24)
        result = metrics(points,cells,boundary,radius)
        bottom = points[np.isclose(points[:,1],0)]
        tip_error = float(np.min(np.linalg.norm(bottom-[a,0],axis=1)))
        assert tip_error < 1e-12
        assert result['relative_area_error'] < 1e-4
        radius_error = result['maximum_sampled_outer_radius_error']/radius
        # Retain the coarse rejection; use the same target for every mesh.
        geometry_gate = bool(radius_error < 1e-4)
        result.update(half_crack_length=a,core_spacing=h,width=width,height=height,
                      radius=radius,radial_layers=24,tip_node_error=tip_error,
                      relative_radius_error=radius_error,passes_target_radius_gate=geometry_gate)
        records.append(result)
        bindings[str(path)] = sha(path)
    for path in [Path(__file__), Path(__file__).with_name('rectangular_circular_mesh.py'),
                 Path(__file__).with_name('circular_mesh.py')]:
        bindings[str(path)] = sha(path)
    for a in [5.,10.]:
        sequence = [r for r in records if r['half_crack_length'] == a]
        assert sequence[-1]['passes_target_radius_gate']
        assert sequence[-1]['relative_radius_error'] < sequence[0]['relative_radius_error']
    output.write_text(json.dumps(dict(scope=__doc__,geometry_refinement_study_passed=True,records=records,
        target_relative_radius_gate=1e-4,coarse_rejection_preserved=True,
        authority='eq:active-exterior-circle-measure; numerical geometry only',
        limitations=['No compiled equilibrium, flow or propagation evidence.',
                     'Element positivity is sampled at ninth-order quadrature, not an interval proof.',
                     'The Cartesian core has the stated spacing; the exterior ring is graded.'],
        bindings=bindings),indent=2)+'\n')
    print(output,flush=True)


if __name__ == '__main__':
    main()
