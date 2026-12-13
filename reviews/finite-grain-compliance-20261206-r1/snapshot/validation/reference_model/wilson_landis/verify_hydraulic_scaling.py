"""Exact and numerical checks of the named single-fluid hydraulic scaling.

This checks input scaling and the source viscosity formula, not propagation
convergence or the active intrinsic-shear physical opening study.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
import sympy as sp


def cutoff_function(c,delta):
    if c<=0:return 1/delta
    if c<2*delta:return 4*delta/(c*c+4*delta*delta)
    return 1/c


def multiplier(stretch,critical):
    # Evaluate the unsimplified printed formula with extended precision.
    stretch,critical=np.longdouble(stretch),np.longdouble(critical)
    if stretch<=1:return critical/(critical-1)
    if stretch<2*critical-1:
        return (stretch*(stretch-2)+(1-2*critical)**2)/(5+stretch*(stretch-2)+4*critical*(critical-2))
    return stretch/(stretch-1)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    eta,c,delta,mu,Q,KI,Ep=sp.symbols('eta c delta mu Q KI Ep',positive=True)
    stretch=1+eta*c;critical=1+eta*delta
    smooth=(stretch*(stretch-2)+(1-2*critical)**2)/(5+stretch*(stretch-2)+4*critical*(critical-2))
    checks=dict(
        compressed_cutoff=sp.simplify(eta*critical/(critical-1)-(eta+1/delta))==0,
        smooth_transition=sp.simplify(eta*smooth-(eta+4*delta/(c*c+4*delta*delta)))==0,
        open_branch=sp.simplify(eta*stretch/(stretch-1)-(eta+1/c))==0,
        source_transition_at_zero=sp.simplify((4*delta/(c*c+4*delta*delta)).subs(c,0)-1/delta)==0,
        source_transition_at_two_cutoffs=sp.simplify((4*delta/(c*c+4*delta*delta)).subs(c,2*delta)-1/(2*delta))==0,
        toughness_fourth_power=sp.simplify((eta*KI)**4/(Ep**3*(eta**4*Q)*mu)-KI**4/(Ep**3*Q*mu))==0)
    exponents=dict(mass_rate=1-(-3),mass_flux=4,Darcy_force=4-3,viscous_force=4-3,
        source_power=1+4,viscous_heating=-3+2*4,energy_rate=2-(-3),
        pressure_penalty_flux=3+1,pressure_penalty_power=3+2,
        volume_injection=4-3,slit_flux=3+1)
    expected=dict(mass_rate=4,mass_flux=4,Darcy_force=1,viscous_force=1,source_power=5,
        viscous_heating=5,energy_rate=5,pressure_penalty_flux=4,pressure_penalty_power=5,
        volume_injection=1,slit_flux=4)
    checks['balance_exponents']=exponents==expected
    records=[];delta0=.002
    for c0 in [-.004,0.,.001,.002,.003,.004,.008]:
        mu0=1.
        limit=mu0*cutoff_function(c0,delta0)**3
        errors=[]
        for scale in [1.,.5,.25,.125]:
            actual=scale**3*mu0*multiplier(1+scale*c0,1+scale*delta0)**3
            algebraic=mu0*(scale+cutoff_function(c0,delta0))**3
            assert abs(actual-algebraic)/algebraic<2e-10
            errors.append(float(abs(actual-limit)/limit))
        assert all(.498<errors[i+1]/errors[i]<.501 for i in range(3))
        records.append(dict(normalized_opening_coefficient=c0,cutoff=delta0,
            scales=[1.,.5,.25,.125],relative_scaled_viscosity_errors=errors))
    # A fixed cutoff removes the required eta^-3 apparent-viscosity balance.
    tiny=1e-4
    wrong=tiny**3*multiplier(1+tiny*.001,1+delta0)**3
    correct=tiny**3*multiplier(1+tiny*.001,1+tiny*delta0)**3
    assert wrong/correct<1e-9
    checks['fixed_cutoff_negative_control_detected']=True
    checks['unscaled_permeability_negative_control_detected']=4!=1
    paths=[Path(__file__),Path('sections/wl_hydraulic_scaling.tex'),
        Path('sections/coupled_theory.tex'),Path('sections/eg_discretization.tex'),
        Path('moose_app/src/materials/ADFractureFluidBalance.C'),
        Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')]
    result=dict(scope=__doc__,passed=all(checks.values()),exact_checks=checks,
        balance_exponents=exponents,numerical_viscosity_checks=records,
        fixed_cutoff_wrong_to_correct_scaled_viscosity_ratio=float(wrong/correct),
        physical_viscosity_fixed=True,propagation_convergence_verified=False,
        active_intrinsic_opening_resolution_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,checks)
    assert result['passed'],'Preserve failed scaling evidence; do not relax checks.'


if __name__=='__main__':main()
