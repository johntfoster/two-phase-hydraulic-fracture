"""Replay unchanged section-integration gates with the conditioned inverse."""
from pathlib import Path
import hashlib
import json
import sys

from measure_conditioned_compliant_flow_profiles import conditioned_phase_section
import conditioned_opening_geometry as geometry
from wilson_landis import verify_section_profiles as original


def main():
    original.phase_section = conditioned_phase_section()
    original.main()
    name = sys.argv[sys.argv.index('--name')+1]
    out = Path('validation/evidence/reference-model')/(name+'.json')
    result = json.loads(out.read_text())
    paths = [Path(__file__), Path(geometry.__file__),
             Path(__file__).with_name('measure_conditioned_compliant_flow_profiles.py')]
    result.update(conditioned_section_scope=__doc__)
    result['bindings'].update({str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
