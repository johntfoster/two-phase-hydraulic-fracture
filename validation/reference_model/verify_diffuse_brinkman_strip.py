"""Analytic limits and permeability/length sweeps of a fixed diffuse strip."""
from pathlib import Path
from dataclasses import replace
import argparse,hashlib,json
import numpy as np
from diffuse_brinkman_strip import Strip,solve


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    controls=[]
    case=Strip(permeability=.2,length=1.,fraction=.2,viscosity=.7,pressure_gradient_magnitude=1.,relative_permeability=1.,half_width_over_length=1.)
    for name,drag,shear in [('Poiseuille',0.,1.),('uniform_Brinkman',.3,.7)]:
        solution,summary=solve(case,constant_weights=(drag,shear),no_slip=True)
        z=np.linspace(0,1,501)
        if drag:
            A=case.fraction*drag/case.permeability;k=np.sqrt(A/shear)
            exact=(1-np.cosh(k*z)/np.cosh(k))/A
            flux=2*case.fraction/case.viscosity*(1-np.tanh(k)/k)/A
        else:
            exact=(1-z*z)/2;flux=2*case.fraction/(3*case.viscosity)
        profile_error=float(np.max(abs(solution.sol(z)[0]-exact)))
        flux_error=abs(summary['volume_flux_per_thickness_m2_s']-flux)/flux
        controls.append(dict(name=name,profile_error=profile_error,relative_flux_error=flux_error,relative_work_error=summary['relative_weak_work_defect']))
        assert profile_error<2e-9 and flux_error<2e-9 and summary['relative_weak_work_defect']<2e-8
    records=[]
    for permeability in [1e-18,1e-16,1e-14,1e-12]:
        _,summary=solve(Strip(permeability=permeability));records.append(summary)
        print(permeability,summary['near_center_scale_m'],summary['excess_over_matrix_flux_m2_s'],summary['relative_weak_work_defect'],flush=True)
    for length in [5e-5,2e-4]:
        _,summary=solve(Strip(length=length));records.append(summary)
    assert max(r['relative_weak_work_defect'] for r in records)<2e-8
    assert all(r['excess_over_matrix_flux_m2_s']>0 for r in records)
    paths=[Path(__file__),Path(__file__).with_name('diffuse_brinkman_strip.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,analytic_controls=controls,records=records,
        specialization='fixed uniform current fraction, stationary skeleton, prescribed exponential damage, constant parallel pressure gradient; no solid or phase-mass solve',
        aperture_inferred_from_flow=False,physical_crack_resolution_verified=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
