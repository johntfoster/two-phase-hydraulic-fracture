"""Verify the independent narrow-strip limit of the active Brinkman closure.

The inner equation is -U''+z^2 U=1 on the real line. Its even solution has
half integral C0=pi Gamma(1/4)/(4 Gamma(3/4)). We check that constant with
independent collocation plus the algebraic far-field tail; no fitted aperture.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.integrate import solve_bvp
from scipy.special import gamma
from diffuse_brinkman_strip import integrate


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
    p.add_argument('--reference',default='diffuse-brinkman-strip-reference-r1');a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    reference_path=E/(a.reference+'.json');reference=json.loads(reference_path.read_text());assert reference['passed']
    C0=float(np.pi*gamma(.25)/(4*gamma(.75)));controls=[]
    for extent in [40.,80.]:
        z=np.unique(np.r_[np.linspace(0,10,301),np.geomspace(10,extent,201)])
        def rhs(z,u):return np.vstack([u[1],z*z*u[0]-1])
        def bc(left,right):return np.array([left[1],right[0]-extent**-2-6*extent**-6-252*extent**-10])
        solution=solve_bvp(rhs,bc,z,np.vstack([1/(1+z*z),np.zeros_like(z)]),tol=2e-10,max_nodes=30000)
        assert solution.success,solution.message
        tail=1/extent+6/(5*extent**5)+252/(9*extent**9)
        numerical=integrate(solution,lambda z,u:u[0],16)+tail
        error=abs(numerical-C0)/C0
        controls.append(dict(extent=extent,tail_corrected_half_integral=numerical,relative_error=error))
        assert error<2e-9
    records=[]
    for row in reference['records']:
        p=row['parameters_SI'];w=row['near_center_scale_m']
        exact=2*C0*p['fraction']*p['pressure_gradient_magnitude']*w**3/p['viscosity']
        records.append(dict(permeability_m2=p['permeability'],length_m=p['length'],scale_m=w,
            actual_excess_flux_m2_s=row['excess_over_matrix_flux_m2_s'],inner_asymptotic_excess_flux_m2_s=exact,
            relative_asymptotic_difference=abs(row['excess_over_matrix_flux_m2_s']-exact)/exact))
    original=records[:4]
    assert original[0]['relative_asymptotic_difference']<original[1]['relative_asymptotic_difference']<original[2]['relative_asymptotic_difference']
    paths=[Path(__file__),Path(__file__).with_name('diffuse_brinkman_strip.py'),reference_path]
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,universal_half_integral=C0,controls=controls,records=records,
        asymptotic_exponents=dict(permeability=.75,damage_length=1.5,current_phase_fraction=.25,viscosity=-1.),
        mechanical_aperture_inferred=False,coupled_fracture_or_item9_verified=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(out,C0,controls)


if __name__=='__main__':main()
