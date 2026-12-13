"""Compiled material SI covariance with nonunit solid, gas and water densities.

Prescribed affine fields test the active material only. They do not establish
coupled flow conservation, fracture growth or an opening-resolution range.
"""
from pathlib import Path
from dataclasses import replace
import argparse,csv,hashlib,json,os,subprocess,time,sys
import numpy as np
from fracture_case_data import CaseData,Scales
from generate_one_solid_probe import one_solid_probe
sys.path.insert(0,str(Path(__file__).resolve().parent/"wilson_landis"))
from pressure_potential_direction import directional


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    receipt=Path('validation/evidence/reference-model')/(a.name+'.json');assert not receipt.exists()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False)
    output=Path('build/reference-model')/a.name;output.mkdir(exist_ok=False)
    scales=Scales();si=replace(CaseData(),capillary_offset=1.e3,capillary_curvature=2.e4);nd=si.nondimensional(scales)
    app=Path(a.app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();libsha=sha(lib)
    records=[];bindings=[Path(__file__),Path(__file__).with_name('fracture_case_data.py'),Path(__file__).with_name('generate_one_solid_probe.py'),Path(__file__).with_name('generate_material_probe.py'),Path(__file__).with_name('model.py'),app,lib]
    env=dict(os.environ,OMP_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
    for d in [0.,.45,1.]:
        for saturation in [0.,.25]:
            pair=[]
            for units,case,pressure in [('SI',si,2.e5),('normalized',nd,2.e5/scales.pressure)]:
                name=f'{units}-d{d}-S{saturation}'.replace('.','p');deck=runtime/(name+'.i');base=output/name;log=runtime/(name+'.log')
                expected=one_solid_probe(deck,data=case.reference_data(),F=np.diag([1.005,.998,1.]),d=d,pw=pressure,saturation=saturation)
                # Use the independently verified envelope derivative for forces;
                # the old fixed-step scalar difference crosses zero principal strain.
                F=np.diag([1.005,.998,1.]);zero=np.zeros(3)
                equivalent=pressure-case.capillary_offset+case.capillary_curvature*saturation**2/2
                mechanical=case.reference_data();mechanical.fluid_bulk=np.zeros(2);mechanical.capillary_offset=mechanical.capillary_curvature=0.
                for i in range(3):
                    for j in range(3):
                        direction=np.zeros((3,3));direction[i,j]=1.
                        expected[f'fracture_P{i}{j}']=float(directional(F,d,zero,equivalent,mechanical,direction,0.,zero))
                expected['fracture_damage_force']=float(directional(F,d,zero,equivalent,mechanical,np.zeros((3,3)),1.,zero))
                observed={}
                with log.open('w') as f:
                    child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],stdout=f,stderr=subprocess.STDOUT,env=env)
                    while child.poll() is None:
                        try:
                            for line in (Path('/proc')/str(child.pid)/'maps').read_text().splitlines():
                                if 'libfour_phase_fracture-opt.so' in line:
                                    file=Path(line.split()[-1]).resolve();observed[str(file)]=sha(file)
                        except FileNotFoundError:pass
                        time.sleep(.02)
                assert child.returncode==0,(name,log)
                assert set(observed.values())=={libsha},observed
                row=list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
                errors={k:abs(float(row[k])-v)/max(1.,abs(v)) for k,v in expected.items()}
                assert max(errors.values())<2e-6,(name,sorted(errors.items(),key=lambda x:-x[1])[:4])
                pair.append({k:float(row[k]) for k in expected});bindings.extend([deck,log,base.with_suffix('.csv')])
            defects={};zero_gradients={}
            for key,value in pair[0].items():
                divisor=1.
                if key in ['fracture_reference_energy','fracture_equivalent_pressure','fracture_pressure_g','fracture_pressure_w','fracture_damage_force'] or key.startswith('fracture_P'):
                    divisor=scales.pressure
                elif key.endswith('reference_mass'):divisor=scales.density
                elif key.startswith('microstress_'):divisor=scales.pressure*scales.length
                elif key.startswith(('gas_gradient_','water_gradient_')):divisor=1/scales.length
                ref=value/divisor;got=pair[1][key]
                if key.startswith(('gas_gradient_','water_gradient_')):
                    zero_gradients[key]=max(abs(ref),abs(got))
                    assert zero_gradients[key]<5e-14,(key,ref,got)
                else: defects[key]=abs(ref-got)/max(1e-12,abs(ref),abs(got))
            # Zero-volume endpoint states are compared in absolute scaled units.
            assert max(defects.values())<2e-8,(d,saturation,sorted(defects.items(),key=lambda x:-x[1])[:4])
            records.append(dict(damage=d,saturation=saturation,maximum_relative_covariance_defect=max(defects.values()),component_defects=defects,analytically_zero_gradient_absolute_scaled_errors=zero_gradients,zero_gradient_absolute_gate=5e-14))
            print(d,saturation,max(defects.values()),flush=True)
    bindings.extend([Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',Path(__file__).parent/'wilson_landis/batched_pressure_potential.py'])
    assert sha(lib)==libsha
    receipt.write_text(json.dumps(dict(passed=True,scope=__doc__,cases=records,library_sha256=libsha,physical_propagation_verified=False,bindings={str(p):sha(p) for p in bindings}),indent=2)+'\n');print(receipt)


if __name__=='__main__':main()
