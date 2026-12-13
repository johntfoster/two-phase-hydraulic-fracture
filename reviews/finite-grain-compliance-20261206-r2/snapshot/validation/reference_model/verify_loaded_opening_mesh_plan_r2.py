"""Independent chord controls for loaded-map normal refinement planning.

Affine and quadratic current maps have closed-form section chords. Check the
selected factors against those chords, retain an insufficient-factor negative
control, and verify that generated reference rows preserve all parent edges.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from plan_loaded_opening_mesh_r2 import choose_factor,predict
from nested_opening_mesh import LOCAL,write_grid


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');root=Path('build/reference-model')/a.name
    assert not out.exists() and not root.exists();root.mkdir();rows=[]
    X=np.asarray(LOCAL,dtype=float)
    for curvature,stretch in [(0.,2.),(.15,1.)]:
        current=np.column_stack([X[:,0]+.05*X[:,1]**2,stretch*X[:,1]+curvature*X[:,1]**2+.3])
        sections=[dict(cells=current[None,:,:],origin=[0.,.3],interval=[-.1,.1])]
        factor=choose_factor(sections,8.)
        for count in [factor,2*factor]:
            geometry=predict(sections,count)[0]
            edges=np.linspace(-1.,1.,count+1);positions=stretch*edges+curvature*edges**2
            full=np.diff(positions);selected=(positions[:-1]<.1-1e-13)&(positions[1:]>-.1+1e-13)
            expected=.2/float(full[selected].max())
            error=abs(geometry['effective_current_elements']-expected)
            assert error<2e-9,(curvature,count,error)
            assert geometry['effective_current_elements']>=8.
            rows.append(dict(curvature=curvature,stretch=stretch,subdivision=count,
                             actual=geometry['effective_current_elements'],independent=expected,error=error))
        insufficient=predict(sections,16)[0]['effective_current_elements']
        assert factor>16 and insufficient<8
    # Dividing selected rows preserves the entire original source and boundary grid.
    x=np.array([0.,2.25,3.75,6.]);old=np.array([0.,2.25,2.9,3.,3.1,3.75,6.]);y=[old[0]]
    for j,(lo,hi) in enumerate(zip(old[:-1],old[1:])):
        y.extend(np.linspace(lo,hi,9 if j in [2,3] else 2)[1:])
    assert np.all(np.isin(old,np.asarray(y)))
    mesh=root/'edge-preserving.msh';cells=write_grid(mesh,x,np.asarray(y));assert cells==3*(len(y)-1)
    paths=[Path(__file__),Path(__file__).with_name('plan_loaded_opening_mesh_r2.py'),
           Path(__file__).with_name('nested_opening_mesh.py'),
           Path(__file__).parent/'wilson_landis/opening_geometry.py',mesh]
    result=dict(scope=__doc__,passed=True,records=rows,insufficient_factor16_detected=True,
                all_reference_edges_preserved=True,coupled_resolution_verified=False,
                bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,True)


if __name__=='__main__':main()
