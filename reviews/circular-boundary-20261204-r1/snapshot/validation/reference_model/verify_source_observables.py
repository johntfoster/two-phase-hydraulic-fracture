"""Independent source-pressure and inverse-density observation checks."""
from pathlib import Path
import hashlib
import json

import numpy as np
from scipy.integrate import quad
from fracture_observables import source_samples,read


def main():
    h=.75
    xy=np.array([[[i*h,j*h],[(i+1)*h,j*h],[(i+1)*h,(j+1)*h],[i*h,(j+1)*h]]
                 for j in range(8) for i in range(8)])
    ids=np.arange(len(xy));records=[];calculated=[]
    for order in [3,7,9]:
        elements,N,weights,_=source_samples({'well_half_width':.75},xy,ids,order)
        x=np.einsum('ij,ijk->ik',N,xy[elements])[:,0]
        p=.2+.4*(x-3);s=.1+.02*(x-3)
        pw=float(weights@p);pg=float(weights@(p+.3*s))
        np.testing.assert_allclose([pw,pg],[.2,.23],rtol=0,atol=2e-14)
        inverse=[float(weights@(1/(1+p/2))),float(weights@(1/(1+p+.3*s)))]
        reference=[quad(lambda z:15/16*(1-z*z)**2/(1+(.2+.4*.75*z)/2),-1,1,epsabs=1e-13)[0],
                   quad(lambda z:15/16*(1-z*z)**2/(1+.23+(.4+.3*.02)*.75*z),-1,1,epsabs=1e-13)[0]]
        if order>=7:np.testing.assert_allclose(inverse,reference,rtol=0,atol=3e-14)
        calculated.append(inverse)
        records.append({'quadrature_order':order,'source_weight_sum':float(weights.sum()),
            'pressure_means':[pw,pg],'inverse_density_means':inverse,
            'independent_1d_adaptive_integrals':reference,
            'maximum_inverse_density_error':float(np.max(abs(np.array(inverse)-reference)))})
    elements,N,weights,_=source_samples({'well_half_width':0,'point_trace':'arithmetic'},xy,ids)
    assert len(elements)==4
    density=np.array([1.1,1.3,1.5,1.7]);right=float(weights@(1/density));wrong=1/float(weights@density)
    assert abs(right-wrong)>1e-3
    previous=Path('validation/evidence/reference-model/gas-water-coinjection-vs-water-t8-observables.json')
    prior=json.loads(previous.read_text());preservation=[]
    for case in prior['cases']:
        new=read(case['case']);assert len(new['history'])==len(case['history'])
        maximum=max(abs(row[key]-old[key]) for row,old in zip(new['history'],case['history'])
            for key in ['actual_injected_volume','inlet_water_pressure','source_gas_saturation','maximum_damage_growth'])
        assert maximum<1e-12,maximum
        preservation.append({'case':case['case'],'maximum_legacy_observable_difference':maximum})
    result={'scope':'Source-weighted pressure and actual injected volume postprocessing; fixed-size biquartic source with known affine fields, independent 1D quadrature and preserved legacy point-source observables',
        'quadrature_tests':records,'inverse_density_averaging_negative_control':{'correct':right,'inverse_of_mean':wrong,'difference':right-wrong},
        'legacy_preservation':preservation,'prior_receipt_sha256':hashlib.sha256(previous.read_bytes()).hexdigest(),
        'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'observer_sha256':hashlib.sha256(Path('validation/reference_model/fracture_observables.py').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/source-observables-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
