"""Combine qualified current inverses with centered reference positions.

Keep the opening fits, physical interpolants and measurement tolerances.
Require both geometry controls before reading a new saved-field case.
"""
from pathlib import Path
import hashlib, json, sys
import conditioned_opening_geometry as geometry
import measure_centered_gradient_opening as entry


def main():
    E = Path('validation/evidence/reference-model')
    qualifications = [E/(name+'.json') for name in
        ['conditioned-current-opening-map-inverse-r1', 'centered-reference-opening-map-controls-r1', 'centered-gradient-opening-reader-controls-r1']]
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path in qualifications:
        check = json.loads(path.read_text()); assert check['passed']
        for source, digest in check['bindings'].items(): assert sha(source) == digest, source
    name = sys.argv[sys.argv.index('--name')+1]
    out = E/(name+'.json'); assert not out.exists()
    entry.inverse_map = geometry.inverse_map; entry.mesh_section = geometry.mesh_section
    entry.main()
    result = json.loads(out.read_text())
    result.update(reference_position_evaluation='cell-centered reference position and Jacobian evaluation; unchanged integration and mapping tolerances',
                  geometry_qualifications=[str(path) for path in qualifications])
    paths = [Path(__file__), Path(geometry.__file__), *qualifications]
    result['bindings'].update({str(path): sha(path) for path in paths})
    out.write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
