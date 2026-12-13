"""Qualify gradient-based numerical evaluation without changing the finite law."""
from pathlib import Path
import argparse,hashlib,json
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Data
from damaged_grain_field_reference import directional as old_directional
from stable_gradient_pressure_potential import evaluate,directional


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    high_path=E/'circular-reader-small-strain-precision-r1.json';high=json.loads(high_path.read_text())
    for p,h in high['bindings'].items():assert sha(p)==h,p
    data=Data(G=np.array([.375,0.]),K=np.array([.625,0.]),Ks=np.array([.6313131313131313,1.]),phi0=np.array([.999,0.]),Gc=np.zeros(2),ell=np.full(2,2.),shape=np.full(2,1.01),fluid_bulk=np.zeros(2),capillary_offset=0.,capillary_curvature=0.)
    precise=[]
    for row in high['records']:
        H=np.diag(row['H_diagonal'])
        value=float(directional(H,.35,np.zeros(3),0.,data,np.zeros((3,3)),1.,np.zeros(3)))
        error=abs(value-row['damage_derivative_reference'])/row['reference_Gc']
        assert error<1e-13
        precise.append(dict(opening_scale=row['opening_scale'],damage_derivative=value,error_divided_by_Gc=error,
            original_error_divided_by_Gc=row['total_error_divided_by_Gc']))
    data=Data(G=np.array([3.,0.]),K=np.array([8.,0.]),Ks=np.array([8/.3,1.]),phi0=np.array([.8,0.]),Gc=np.array([.04,0.]),ell=np.full(2,.6),shape=np.full(2,1.01),fluid_bulk=np.zeros(2),capillary_offset=0.,capillary_curvature=0.)
    directions=[];gradient=np.array([.2,-.1,.05]);dgradient=np.array([.1,.03,-.02]);dd=.2
    dH=np.array([[.03,.02,0.],[-.01,-.04,.01],[0.,0.,.02]])
    for H in [np.diag([.02,-.03,.01]),np.array([[.1,.02,.01],[-.015,.03,0.],[0.,.01,-.02]])]:
        for d in [.2,.55,.8]:
            for pressure in [-.1,0.,.3]:
                for beta in [0.,1/data.Ks[0]]:
                    state=evaluate(H,d,gradient,pressure,data,beta)
                    assert 0<state['pore_fraction']<1
                    value=float(directional(H,d,gradient,pressure,data,dH,dd,dgradient,beta))
                    old=float(old_directional(np.eye(3)+H,d,gradient,pressure,data,dH,dd,dgradient,beta_s=beta))
                    overlap=abs(value-old)/max(abs(value),abs(old),1e-10)
                    assert overlap<2e-10
                    errors=[]
                    for eps in [1e-4,3e-5,1e-5]:
                        plus=evaluate(H+eps*dH,d+eps*dd,gradient+eps*dgradient,pressure,data,beta)['potential']
                        minus=evaluate(H-eps*dH,d-eps*dd,gradient-eps*dgradient,pressure,data,beta)['potential']
                        fd=float((plus-minus)/(2*eps));errors.append(abs(fd-value)/max(abs(value),abs(fd),1e-10))
                    assert min(errors)<2e-8
                    directions.append(dict(damage=d,pressure=pressure,beta_s=float(beta),
                        directional=value,old_well_conditioned_relative_difference=overlap,
                        finite_difference_relative_errors=errors,mineral_residual=float(state['mineral_residual'])))
    paths=[Path(__file__),Path(__file__).with_name('stable_gradient_pressure_potential.py'),high_path,
        Path(__file__).parents[1]/'damaged_grain_field_reference.py',Path(__file__).parents[1]/'model.py']
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,high_precision_controls=precise,
        finite_directional_controls=directions,material_or_tolerance_change=False,
        saved_field_assembly_qualified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,'80digit max',max(r['error_divided_by_Gc'] for r in precise),
        'FD max best',max(min(r['finite_difference_relative_errors']) for r in directions),flush=True)


if __name__=='__main__':
    main()
