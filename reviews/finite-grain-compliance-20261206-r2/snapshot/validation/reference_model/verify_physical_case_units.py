"""Independent SI/nondimensional covariance before physical-viscosity fracture.

This verifies material states, analytic fraction gradients, storage increments,
fluxes and dissipation scales. It does not verify a coupled propagating crack.
"""
from pathlib import Path
from dataclasses import asdict,replace
import argparse,hashlib,json
import numpy as np
from fracture_case_data import CaseData,Scales,generate_case
from fracture_injection import generate
from intrinsic_fraction_gradient import fractions_and_gradient
from model import evaluate


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);args=parser.parse_args()
    out=Path('validation/evidence/reference-model')/(args.name+'.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False)
    scales=Scales();physical=replace(CaseData(),capillary_offset=1.e3,capillary_curvature=2.e4)
    normalized=physical.nondimensional(scales);errors={};records=[];bindings=[]
    def check(name,a,b,relative=False):
        a,b=np.asarray(a),np.asarray(b);err=float(np.max(abs(a-b))/max(1e-280 if relative else 1.,float(np.max(abs(a))),float(np.max(abs(b)))))
        errors[name]=max(errors.get(name,0.),err);assert err<2e-10,(name,a,b,err)
    for damage in [0.,.45,1.]:
        for saturation in [0.,.25,1.]:
            for pressure in [0.,2.e5]:
                F=np.array([[1.005,.002,0.],[0.,.998,0.],[0.,0.,1.]])
                gradient=np.array([.13,-.04,0.]) if damage==.45 else np.zeros(3)
                state_si=evaluate(F,damage,gradient/scales.length,pressure,saturation,physical.reference_data())
                state=evaluate(F,damage,gradient,pressure/scales.pressure,saturation,normalized.reference_data())
                for key in ['fractions','volumes','solid_phi']:check(key,state_si[key],state[key])
                for key in ['energy','potential','pE','pg','pw']:check(key,state_si[key]/scales.pressure,state[key])
                check('phase_mass',state_si['masses']/scales.density,state['masses'])
                next_si=evaluate(F,damage,gradient/scales.length,pressure+100.,saturation,physical.reference_data())
                next_nd=evaluate(F,damage,gradient,(pressure+100.)/scales.pressure,saturation,normalized.reference_data())
                check('mass_rate',(next_si['masses']-state_si['masses'])/scales.density/.1,(next_nd['masses']-state['masses'])/.1)
                dF=np.arange(27).reshape(3,3,3)*.0002
                H=np.diag([.02,-.01,0.]) if damage==.45 else np.zeros((3,3))
                gp=np.array([.002,.001,0.]);gS=np.array([.02,-.01,0.]) if 0<saturation<1 else np.zeros(3)
                a=fractions_and_gradient(F,damage,gradient/scales.length,pressure,saturation,dF/scales.length,H/scales.length**2,gp*scales.pressure/scales.length,gS/scales.length,physical.reference_data())
                b=fractions_and_gradient(F,damage,gradient,pressure/scales.pressure,saturation,dF,H,gp,gS,normalized.reference_data())
                for key in ['reference_fraction_gradient','spatial_fraction_gradient']:
                    check(key,np.asarray(a[key])*scales.length,b[key])
                shear_weight=1+physical.degradation_shape*np.expm1(np.log((physical.degradation_shape-1)/physical.degradation_shape)*(1-damage)**2)
                D=np.array([[3.,2.,0.],[2.,-1.,0.],[0.,0.,0.]])
                D-=np.eye(3)*np.trace(D)/3
                relative=np.array([.003,-.001,0.]);relative_nd=relative/scales.velocity
                for phase in range(2):
                    mu_si=[physical.gas_viscosity,physical.water_viscosity][phase]
                    mu=[normalized.gas_viscosity,normalized.water_viscosity][phase]
                    phi=state['fractions'][phase]
                    heat_si=2*shear_weight*phi*mu_si*np.sum(D*D)
                    heat=2*shear_weight*phi*mu*np.sum((D*scales.time)**2)
                    check('shear_heating_relative',heat_si*scales.time/scales.pressure,heat,relative=True)
                    drag_si=(1-shear_weight)*phi**2*mu_si/physical.permeability*np.dot(relative,relative)
                    drag=(1-shear_weight)*phi**2*mu/normalized.permeability*np.dot(relative_nd,relative_nd)
                    check('darcy_heating_relative',drag_si*scales.time/scales.pressure,drag,relative=True)
                    check('reference_mass_flux',state_si['masses'][phase]*relative/(scales.density*scales.velocity),state['masses'][phase]*relative_nd,relative=True)
                records.append(dict(damage=damage,saturation=saturation,pressure_Pa=pressure))
    negative_controls=dict(omitted_viscosity_time_scale=abs(1-scales.time),unit_gas_density=abs(1-normalized.densities[1]))
    assert min(negative_controls.values())>.5
    # Default wrapping must not change any old factory bytes or data.
    for gas in [0.,.25]:
        for condensed in [False,True]:
            a=runtime/f'baseline-{gas}-{condensed}.i';b=runtime/f'default-{gas}-{condensed}.i'
            first=generate(a,gas=gas,condensed=condensed);second=generate_case(b,gas=gas,condensed=condensed)
            assert a.read_bytes()==b.read_bytes() and first==second;bindings.extend([a,b])
    parts={};deck=runtime/'physical-nondimensional.i'
    data=generate_case(deck,case=normalized,components=parts,gas=.25,condensed=True,well_half_width=.75)
    assert parts['Materials']['active']['fluid_bulk']==f"'{normalized.gas_bulk} {normalized.water_bulk}'"
    for phase,mu in [('g',normalized.gas_viscosity),('w',normalized.water_viscosity)]:
        for prefix in ['flow_','eg_transport_']:
            assert parts['Materials'][prefix+phase]['permeability']==normalized.permeability
            assert parts['Materials'][prefix+phase]['viscosity']==mu
    assert parts['Kernels']['damage']['rate_coefficient']==normalized.damage_viscosity
    assert str(normalized.length) in parts['Functions']['starter']['expression']
    # Source input is total reference mass rate per unit thickness in 2D.
    check('injected_volume',.01*scales.mass_rate_per_thickness/physical.densities[2],.01/normalized.densities[2]*scales.length**2/scales.time)
    bindings.extend([deck,Path(__file__),Path(__file__).with_name('fracture_case_data.py'),Path(__file__).with_name('fracture_injection.py'),Path(__file__).with_name('model.py'),Path(__file__).with_name('intrinsic_fraction_gradient.py'),Path(__file__).with_name('input_file.py')])
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,states=records,scales_SI=asdict(scales),prescribed_SI=asdict(physical),normalized=asdict(normalized),material=data,maximum_scaled_errors=errors,negative_controls=negative_controls,default_deck_cases=4,physical_opening_or_propagation_verified=False,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in bindings}),indent=2)+'\n');print(out,errors)


if __name__=='__main__':main()
