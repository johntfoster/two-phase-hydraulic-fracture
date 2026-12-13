"""Check the local Helmholtz/mass chain rule of the active one-solid model.

Traces: ct-pressures-potentials, ct-mineral-pressure-residual,
active-constituent-piola and ct-total-energy-integral. This checks local
thermodynamics, not the transient FE energy/source/transport ledger.
"""
from pathlib import Path
from dataclasses import replace
import argparse
import hashlib
import json
import sys

import numpy as np

from model import Data, evaluate

sys.path.insert(0, str(Path(__file__).parent/'wilson_landis'))
from pressure_potential_direction import directional


def derivative(function, step):
    return (function(-2*step)-8*function(-step)+8*function(step)-function(2*step))/(12*step)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    data = Data(G=np.array([.3,0.]), K=np.array([.6,0.]), Ks=np.array([3.,1.]),
                phi0=np.array([.8,0.]), rho0=np.array([1.,1.,.8,1.2]),
                fluid_bulk=np.array([1.,10.]), Gc=np.array([.0025,0.]),
                ell=np.array([.5,1.]), capillary_offset=.02, capillary_curvature=.2)
    F = np.array([[1.08,.04,0.],[-.01,.98,.02],[0.,0.,1.01]])
    dF = np.array([[.06,-.02,.01],[.01,-.03,0.],[0.,.01,.02]])
    gradient = np.array([.1,-.2,.05]); dgradient = np.array([-.03,.04,.01])
    cases = [('compressible_water',0.,0.,.1,.25,.02,10.,1.,0.,0.),
             ('capillary_two_fluid',.3,.07,.1,.25,.02,10.,1.,.2,.02),
             ('capillary_suction',.3,-.04,-.04,.6,-.03,10.,1.,.4,.01),
             ('fully_damaged',.4,.06,.2,1.,0.,10.,1.,.2,.02),
             ('incompressible_water',0.,0.,.1,.25,.02,0.,1.,0.,0.),
             ('incompressible_two_fluid',.3,.07,.1,.25,.02,0.,0.,.2,.02),
             ('pure_gas',1.,0.,.1,.25,.02,10.,1.,0.,0.)]
    records = []
    for name,S,dS,pw,damage,ddamage,Kw,Kg,curvature,offset in cases:
        current = replace(data,fluid_bulk=np.array([Kg,Kw]),
                          capillary_offset=offset,capillary_curvature=curvature)
        state = evaluate(F,damage,gradient,pw,S,current)
        assert min(state['fractions']) >= 0
        pressure = np.array([state['pg'],state['pw']])
        mu = np.array([p/rho if K == 0 else K/rho*np.log1p(p/K)
                       for p,K,rho in zip(pressure,current.fluid_bulk,current.rho0[2:])])
        bath = replace(current,fluid_bulk=np.zeros(2),capillary_offset=0.,capillary_curvature=0.)
        mechanical = float(directional(F,damage,gradient,state['pE'],bath,dF,ddamage,dgradient))

        def shifted(t):
            return evaluate(F+t*dF,damage+t*ddamage,gradient+t*dgradient,
                            pw+t*.05,S+t*dS,current)

        estimates = []
        for step in [1e-4,5e-5]:
            energy_rate = float(derivative(lambda t: shifted(t)['energy'],step))
            mass_rates = derivative(lambda t: shifted(t)['masses'],step)
            chemical = float(mu@mass_rates)
            scale = max(abs(energy_rate),abs(mechanical),abs(chemical),1e-8)
            error = abs(energy_rate-mechanical-chemical)/scale
            estimates.append(dict(step=step,energy_rate=energy_rate,
                mechanical_pressure_potential_rate=mechanical,
                chemical_mass_rate=chemical,mass_rates=mass_rates.tolist(),
                relative_chain_defect=error,passed=bool(error<1e-7)))
        records.append(dict(case=name,chemical_potentials=mu.tolist(),estimates=estimates,
                            passed=all(r['passed'] for r in estimates)))
    paths = [Path(__file__),Path(__file__).with_name('model.py'),
             Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',
             Path(__file__).parent/'wilson_landis/batched_pressure_potential.py']
    result = dict(scope=__doc__,passed=all(r['passed'] for r in records),records=records,
        relative_gate=1e-7,finite_difference='independent five-point energy and mass differences at two steps',
        FE_transient_energy_and_source_ledger_audited=False,
        energy_stability_or_propagation_established=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,result['passed'],[(r['case'],max(x['relative_chain_defect'] for x in r['estimates'])) for r in records])
    assert result['passed'], 'Preserve failed thermodynamic chain-rule evidence.'


if __name__ == '__main__':
    main()
