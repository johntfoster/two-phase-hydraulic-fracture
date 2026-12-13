"""Check measured current spacing against affine transformed cell widths."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from deformed_normal_opening import sampling_plan
from verify_deformed_normal_opening import fixture


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    records=[]
    for angle in [0.,.71,1.8]:
        R=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        for affine in [np.eye(2),np.array([[1.2,.3],[.1,.9]])]:
            A=R@affine;opening=.02
            field,normal=fixture(A,opening)
            row=field.measure(0.,0.,sampling_plan(.1),localization=False)
            geometry=row['candidate_opening_current_geometry']
            # Along the normal cut, each central reference layer has width.1.
            # Its affine normal stretch is det(A)/norm(A*T); half the jump
            # is added to each of the two central layers.
            exact_spacing=.1*np.linalg.det(A)/np.linalg.norm(A[:,0])+opening/2
            error=max(abs(geometry[k]-exact_spacing) for k in
                      ['current_spacing_minimum','current_spacing_median','current_spacing_maximum'])
            exact_count=opening/exact_spacing
            count_error=abs(geometry['effective_current_elements']-exact_count)
            assert error<2e-12 and count_error<2e-12,(angle,error,count_error)
            records.append(dict(angle=angle,affine=affine.tolist(),exact_current_spacing=exact_spacing,
                maximum_spacing_error=error,exact_effective_elements=exact_count,effective_elements_error=count_error))
    paths=[Path(__file__),Path('validation/reference_model/verify_deformed_normal_opening.py'),
           Path('validation/reference_model/deformed_normal_opening.py'),
           Path('validation/reference_model/conditioned_opening_geometry.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,
        absolute_gate=2e-12,physical_opening_resolution_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(out,flush=True)


if __name__=='__main__':main()
