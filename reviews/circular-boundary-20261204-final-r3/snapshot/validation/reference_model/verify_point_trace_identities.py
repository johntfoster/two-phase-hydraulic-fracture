"""Exact arithmetic-trace conservation, invariance and density-tangent identities."""
from pathlib import Path
import hashlib
import json
import sympy as sp


def main():
    Q,rho0,K,c=sp.symbols('Q rho0 K c',positive=True)
    records=[]
    for count in [1,2,4,8]:
        v=sp.symbols('v:'+str(count));p=sp.symbols('p:'+str(count));e=sp.symbols('e:'+str(count))
        weight=sp.Rational(1,count)
        density=[rho0*(1+pressure/K) for pressure in p]
        mass=-Q*sum(weight*test for test in v)
        assert sp.expand(mass.xreplace(dict.fromkeys(v,c))+Q*c)==0
        assert sp.expand(mass+Q*sum(weight*test for test in reversed(v)))==0
        volume=-Q/rho0*sum(weight*rho*test for rho,test in zip(density,v))
        for i in range(count):
            assert sp.expand(sp.diff(volume,p[i])+Q*weight*v[i]/K)==0
        rates=[Q/rho0*weight*rho for rho in density]
        total_mass_rate=sum(rates)
        density_trace=sum(weight*rho for rho in density)
        assert sp.simplify(total_mass_rate/density_trace-Q/rho0)==0
        assert sp.simplify(volume+total_mass_rate/density_trace*sum(weight*rho*test for rho,test in zip(density,v)))==0
        assert sp.simplify(sum(rate/rho for rate,rho in zip(rates,density))-Q/rho0)==0
        source_work=sum(rate*energy for rate,energy in zip(rates,e))
        assert sp.expand(source_work-Q/rho0*sum(weight*rho*energy for rho,energy in zip(density,e)))==0
        records.append({'containing_cells':count,'total_weight':str(count*weight),
            'continuous_test_and_mass_conservation':'exact zero',
            'numbering_permutation_difference':'exact zero',
            'prescribed_volume_density_tangent':'exact zero',
            'prescribed_volume_total':'exact zero','total_mass_over_density_trace_equals_input_volume_rate':'exact zero','local_mass_source_work':'exact zero'})
    result={'scope':'Fixed reference geometry, equal incidence weights, reference mass and prescribed-volume rates; independent symbolic identities only',
        'cases':records,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/arithmetic-point-trace-identities.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':main()
