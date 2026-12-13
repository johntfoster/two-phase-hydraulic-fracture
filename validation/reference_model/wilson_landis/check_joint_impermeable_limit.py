"""Check an admissible joint material/small-opening benchmark parameter path.

Use the existing finite energy with beta_s=0. The material parameters vary
along this path: this is distinct from reducing strain at fixed material data.
High-precision homogeneous constitutive checks do not verify a compiled
material, coupled KGD propagation, spatial convergence or physical apertures.
"""
from pathlib import Path
import argparse
import json
import mpmath as mp
from capture_wl_diagnostic_states import sha


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);a=parser.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    mp.mp.dps=70
    G,K,ell,Ghat,shape=map(mp.mpf,['.375','.625','2','.0000009375','1.01'])
    cp,cs=mp.mpf('.01'),mp.mpf('.001')
    matrices=[mp.diag([mp.mpf(v) for v in row]) for row in
              [('.02','.01','0'),('-.02','-.01','0'),('.02','-.01','0')]]
    matrices.append(mp.matrix([[0,mp.mpf('.02'),0],[0,0,0],[0,0,0]]))
    dot=lambda v,w:sum(v[i]*w[i] for i in range(3))
    def spectral(e):
        tr=sum(e);lam=K-2*G/3
        plus=lam/2*max(tr,0)**2+G*sum(max(x,0)**2 for x in e)
        minus=lam/2*min(tr,0)**2+G*sum(min(x,0)**2 for x in e)
        return plus,minus
    rows=[]
    for eta in [mp.mpf(10)**(-k) for k in range(2,9)]:
        porosity=cp*mp.sqrt(eta);storage=cs*eta;solid=1-porosity
        disc=(1-porosity)**2-4*K*storage;assert disc>0
        delta=2*K*storage/((1-porosity)+mp.sqrt(disc))
        B=porosity+delta;Ks=K/(1-B)
        assert 0<porosity<B<1 and abs((solid-K/Ks)/Ks-storage)<mp.mpf('1e-65')
        maximum_volume_error=mp.mpf(0);maximum_energy_error=mp.mpf(0);minimum_pore=mp.inf;root_residual=mp.mpf(0)
        for H in matrices:
            F=mp.eye(3)+eta*H;J=mp.det(F);inv=F**-1;assert J>0
            eigen=mp.eigsy(F.T*F,eigvals_only=True);hencky=[mp.log(x)/2 for x in eigen]
            trace=sum(hencky);plus,minus=spectral(hencky)
            W=G/2*(J**(-mp.mpf(2)/3)*sum((F.T*F)[i,i] for i in range(3))-3)+K/2*mp.log(J)**2
            linear=mp.eigsy((H+H.T)/2,eigvals_only=True);Lplus,Lminus=spectral(linear);trH=sum(H[i,i] for i in range(3))
            for d in map(mp.mpf,['0','.3','.7','1']):
                chi=d*d*(3-2*d);gd=shape*(1-((shape-1)/shape)**((1-d)**2))
                gradient=mp.matrix([d*(1-d)/4,-d*(1-d)/8,0]);spatial=inv.T*gradient
                gamma=(d*d/ell+ell*dot(gradient,gradient))/2
                h=Ghat*eta**2/solid*(d*d/ell+ell*dot(spatial,spatial))/2
                elastic=W*(gd*plus+minus)/(plus+minus)
                for phat in map(mp.mpf,['.001','-.0003']):
                    p=eta*phat;C=storage*(1-chi);x=(1-B)*(1-chi)
                    r0=mp.exp(x*mp.log(J)/solid);z=C*(p+h)*r0/solid
                    assert z>-1/mp.e
                    r=r0 if z==0 else r0*mp.lambertw(z)/z
                    residual=solid*mp.log(r)+C*(p+h)*r-x*mp.log(J)
                    root_residual=max(root_residual,abs(residual));assert r>0 and solid/r+C*(p+h)>0
                    volume=J-solid*r;pore=volume/J;assert pore>0
                    energy=elastic+C*(p+h)**2*r*r/2+solid*r*h
                    centered=(energy-p*volume+p*porosity)/eta**2
                    leading=gd*Lplus+Lminus+Ghat*gamma-chi*phat*trH
                    maximum_volume_error=max(maximum_volume_error,abs((volume-porosity)/eta-chi*trH))
                    maximum_energy_error=max(maximum_energy_error,abs(centered-leading));minimum_pore=min(minimum_pore,pore)
        rows.append(dict(eta=float(eta),reference_porosity=float(porosity),intact_B=float(B),K_s=float(Ks),storage=float(storage),
            maximum_scaled_volume_error=float(maximum_volume_error),maximum_scaled_energy_error=float(maximum_energy_error),
            minimum_sampled_pore_fraction=float(minimum_pore),maximum_mineral_root_residual=float(root_residual)))
    rates={key:[float(mp.log(mp.mpf(str(rows[i][key]))/mp.mpf(str(rows[i+1][key])))/mp.log(10)) for i in range(len(rows)-1)]
           for key in ['maximum_scaled_volume_error','maximum_scaled_energy_error']}
    passed=all(.45<values[-1]<.55 for values in rates.values())
    result=dict(passed=passed,scope=__doc__,precision_decimal_digits=70,
        equations=dict(porosity='0.01 sqrt(eta)',storage='0.001 eta',B='porosity + 2 K storage / (1-porosity+sqrt((1-porosity)^2-4 K storage))',
                       K_s='K/(1-B)',scaled_volume_limit='(J phi_w-porosity)/eta -> chi(d) tr(H)',
                       centered_potential_limit='(Psi-p J phi_w+p porosity)/eta^2 -> gd Omega+ + Omega- + Ghat gamma - chi p_hat tr(H)'),
        data_vary_along_material_path=True,existing_fixed_material_hydraulic_test_superseded=False,
        constitutive_model_changed=False,beta_s=0,expected_leading_error_order=.5,observed_orders=rates,rows=rows,
        states_per_eta=len(matrices)*4*2,compiled_material_verified=False,coupled_KGD_verified=False,
        physical_opening_range_verified=None,
        bindings={str(p):sha(p) for p in [Path(__file__),Path('sections/coupled_theory.tex'),Path('sections/wl_hydraulic_scaling.tex')]})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,passed,rates,flush=True)
    assert passed,'Preserve a failed asymptotic-order check.'


if __name__=='__main__':main()
