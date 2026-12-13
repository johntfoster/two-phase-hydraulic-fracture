"""Verify the reference-model finite-deformation reduction to Wilson--Landis."""

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

K, shear, B0, solid0, N = 8., 3., .7, .8, 8 / ((.7-.2)*(1-.7))
Ks = K/(1-B0)
rho0, Gcs, ell, shape = 2., .04, .3, 1.01
gradient = np.array([.1, -.07, .02])


def parts(strain):
    values = np.linalg.eigvalsh(strain)
    trace = np.trace(strain)
    lam = K - 2 * shear / 3
    return (lam / 2 * max(trace, 0)**2 + shear * np.sum(np.maximum(values, 0)**2),
            lam / 2 * min(trace, 0)**2 + shear * np.sum(np.minimum(values, 0)**2))


def weights(d):
    chi = d*d*(3-2*d)
    return shape*(1-((shape-1)/shape)**((1-d)**2)), chi


def constituent(F, r, d, grad, scale):
    """Specific bulk energy and current-solid-volume crack energy."""
    J = np.linalg.det(F)
    values = np.linalg.eigvalsh(F.T @ F)
    log_strain = .5*np.log(values)
    trace = np.log(J)
    lam = K - 2*shear/3
    plus = lam/2*max(trace, 0)**2 + shear*np.sum(np.maximum(log_strain, 0)**2)
    minus = lam/2*min(trace, 0)**2 + shear*np.sum(np.minimum(log_strain, 0)**2)
    deviatoric = 2*(log_strain-np.mean(log_strain))
    drained = shear/2*np.sum(np.expm1(deviatoric)-deviatoric) + K/2*trace**2
    # Exactly partition the reference drained energy, preserving pure compression.
    split = (weights(d)[0]*plus+minus)/(plus+minus) if plus+minus > 1e-28 else 0.
    _, chi = weights(d)
    residual = (1-B0)*(1-chi)*np.log(J)-solid0*np.log(r)
    bulk = (split*drained+N*residual**2/(2*(1-chi)))/(solid0*rho0)
    spatial = np.linalg.solve(F.T, grad)
    crack = scale**2*Gcs*(d*d/(4*ell)+ell*np.dot(spatial,spatial))
    return bulk, crack


def equilibrium(F, p, d, grad, scale):
    """Solve the parent intrinsic-pressure equation before evaluating H."""
    J = np.linalg.det(F)
    _, chi = weights(d)
    _, h = constituent(F, 1., d, grad, scale)

    def pressure_residual(r):
        residual = (1-B0)*(1-chi)*np.log(J)-solid0*np.log(r)
        return -N*residual/((1-chi)*r)+h+p

    r = brentq(pressure_residual, .25, 2., xtol=5e-15)
    bulk, h = constituent(F, r, d, grad, scale)
    H = solid0*rho0*bulk+solid0*r*h-p*(J-solid0*r)
    return H, J-solid0*r, r


def limit_energy(A, p, d, grad):
    plus, minus = parts((A+A.T)/2)
    g, chi = weights(d)
    b = B0+(1-B0)*chi
    return (g*plus+minus-b*np.trace(A)*p-(1-chi)*p*p/(2*N)
            +solid0*Gcs*(d*d/(4*ell)+ell*np.dot(grad,grad)))


def derivative(function, value, step):
    return (function(value+step)-function(value-step))/(2*step)


def verify():
    states = {
        "tension": np.diag([.8,.4,.2]),
        "compression": np.diag([-.8,-.4,-.2]),
        "mixed": np.array([[.8,.2,0],[.2,-.5,.1],[0,.1,.3]]),
        "rotation": np.array([[0,-.6,0],[.6,0,0],[0,0,0]]),
    }
    report = {}
    for name, A in states.items():
        samples=[]
        for d in (.2,.65):
            p0=.3
            target=limit_energy(A,p0,d,gradient)
            _, chi=weights(d)
            target_storage=(B0+(1-B0)*chi)*np.trace(A)+(1-chi)*p0/N
            target_damage=derivative(lambda damage:limit_energy(A,p0,damage,gradient),d,1e-5)
            errors=[]
            for scale in (1e-2,1e-3,1e-4):
                F=np.eye(3)+scale*A
                p=scale*p0
                H, fluid, r=equilibrium(F,p,d,gradient,scale)
                _,h=constituent(F,r,d,gradient,scale)
                mineral = solid0*np.log(r)-(1-B0)*(1-chi)*np.log(np.linalg.det(F))
                mineral += (1-chi)*(p+h)*r/N
                assert abs(mineral)<2e-13
                corrected=(H+(1-solid0)*p)/scale**2
                damage=derivative(lambda damage:equilibrium(F,p,damage,gradient,scale)[0],
                                  d,1e-5)/scale**2
                stress_error=0.
                for i in range(3):
                    for j in range(3):
                        direction=np.zeros((3,3))
                        direction[i,j]=1
                        calculated=derivative(lambda step:equilibrium(F+step*direction,p,d,gradient,scale)[0],0.,scale*1e-5)/scale
                        expected=derivative(lambda step:limit_energy(A+step*direction,p0,d,gradient),0.,1e-5)
                        stress_error=max(stress_error,abs(calculated-expected))
                micro_error=0.
                for i in range(3):
                    direction=np.eye(3)[i]
                    calculated=derivative(lambda step:equilibrium(F,p,d,gradient+step*direction,scale)[0],0.,1e-4)/scale**2
                    expected=2*solid0*Gcs*ell*gradient[i]
                    micro_error=max(micro_error,abs(calculated-expected))
                error=dict(energy=abs(corrected-target),
                           fluid_content=abs((fluid-(1-solid0))/scale-target_storage),
                           damage=abs(damage-target_damage), stress=stress_error,
                           microstress=micro_error)
                errors.append(error)
                samples.append(dict(damage=d,scale=scale,intrinsic_volume=r,errors=error))
            for quantity in errors[0]:
                if errors[-1][quantity]>max(3e-5,errors[0][quantity]/30):
                    raise ValueError(f"Failed limiting derivative {name}/{d}/{quantity}: {errors}")
        report[name]=samples

    # The intact energy is exactly the reference energy at finite deformation.
    intact_errors=[]
    for A in states.values():
        for factor in (.03, .2):
            F=np.eye(3)+factor*A
            for r in (.9, 1., 1.1):
                J=np.linalg.det(F)
                calculated=solid0*rho0*constituent(F,r,0.,np.zeros(3),1.)[0]
                expected=(shear/2*(J**(-2/3)*np.trace(F.T@F)-3)
                          +K/(2*(1-K/(solid0*Ks)))*np.log(J/r)**2
                          +solid0*Ks/2*np.log(r)**2)
                intact_errors.append(abs(calculated-expected))
    assert max(intact_errors)<2e-13
    # Pure finite compression has no damage dependence in the drained split.
    compression_errors=[]
    for d in (.2,.65,.95):
        F=.8*np.eye(3)
        J=np.linalg.det(F)
        _,chi=weights(d)
        r=np.exp((1-B0)*(1-chi)*np.log(J)/solid0)
        calculated=solid0*rho0*constituent(F,r,d,np.zeros(3),1.)[0]
        compression_errors.append(abs(calculated-K/2*np.log(J)**2))
    assert max(compression_errors)<2e-13
    # Frame indifference is tested on the full constituent energy before elimination.
    angle=.63
    Q=np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1.]])
    F=np.eye(3)+.05*states["mixed"]
    base=constituent(F,.98,.4,gradient,1.)
    rotated=constituent(Q@F,.98,.4,gradient,1.)
    objectivity=float(np.max(np.abs(np.array(base)-rotated)))
    assert objectivity<1e-12
    def reference_energy(deformation):
        bulk, crack = constituent(deformation, .98, .4, gradient, 1.)
        return solid0*rho0*bulk + solid0*.98*crack
    step = 1e-6
    left = (reference_energy((1+step)*F)-reference_energy((1-step)*F))/(6*step)
    right = (reference_energy((1+step)**(1/3)*F)-reference_energy((1-step)**(1/3)*F))/(2*step)
    compatibility = abs(left-right)
    assert compatibility < 1e-8
    result=dict(cases=report, maximum_intact_reference_error=max(intact_errors),
                maximum_compression_split_error=max(compression_errors),maximum_objectivity_error=objectivity,
                scalar_distension_identity_defect=compatibility,
                scaling="F=I+t*A, p=t*p_hat, G_cs=t^2*G_cs_hat, damage and reference damage gradient fixed",
                input_sha256={str(Path(__file__)):hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    path=Path("build/wilson-landis/reference-model-reduction")
    path.mkdir(parents=True,exist_ok=True)
    (path/"evidence.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Passed exact intact reference energy, compression split, mineral stationarity, five limiting derivatives, and frame indifference.")
    for quantity in ("energy","stress","fluid_content","damage","microstress"):
        print(quantity,[max(row["errors"][quantity] for rows in report.values() for row in rows if row["scale"]==scale)
                        for scale in (1e-2,1e-3,1e-4)])


if __name__=="__main__":
    verify()
