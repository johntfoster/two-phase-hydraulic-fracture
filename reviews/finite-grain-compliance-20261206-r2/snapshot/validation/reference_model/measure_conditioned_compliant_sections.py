"""Use qualified local-frame inverses for current opening and phase profiles.

Retain the existing patch fits, physical field reconstruction, quadrature,
phase fluxes and acceptance limitations. Only the geometry inverse context
changes; the historical source modules remain unchanged.
"""
from pathlib import Path
import argparse,hashlib,json,sys,types
import conditioned_opening_geometry as geometry


def main():
    p=argparse.ArgumentParser(description=__doc__,add_help=False)
    p.add_argument('--mode',choices=['opening','flow'],required=True)
    p.add_argument('--geometry-qualification',default='conditioned-current-opening-map-inverse-r1')
    a,remaining=p.parse_known_args()
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    qual=Path('validation/evidence/reference-model')/(a.geometry_qualification+'.json')
    check=json.loads(qual.read_text());assert check['passed']
    for path,digest in check['bindings'].items():assert sha(path)==digest,path
    assert '--name' in remaining;name=remaining[remaining.index('--name')+1]
    target=Path('validation/evidence/reference-model')/(name+'.json');assert not target.exists()
    if a.mode=='opening':
        import measure_intrinsic_opening as entry
        entry.inverse_map=geometry.inverse_map;entry.mesh_section=geometry.mesh_section
    else:
        import measure_compliant_flow_profiles as entry
        import section_profiles
        context=dict(section_profiles.phase_section.__globals__,inverse_map=geometry.inverse_map,
                     mesh_section=geometry.mesh_section)
        entry.workflow.phase_section=types.FunctionType(section_profiles.phase_section.__code__,context,
                                                       argdefs=section_profiles.phase_section.__defaults__)
    sys.argv=[sys.argv[0],*remaining];entry.main()
    result=json.loads(target.read_text())
    result.update(geometry_conditioning='centered current-cell Jacobian; unchanged edge and chord algorithms',
                  geometry_qualification=str(qual),conditioned_section_scope=__doc__)
    result['bindings'].update({str(path):sha(path) for path in [Path(__file__),Path(geometry.__file__),qual]})
    target.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
