"""Run fresh compiled probes against an independent scalar-energy reference."""
import argparse,csv,hashlib,json,subprocess,os
from dataclasses import replace
from pathlib import Path
import numpy as np
from model import Data
from generate_material_probe import generate


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--app',type=Path,default=Path('moose_app/four_phase_fracture-opt'))
    parser.add_argument('--evidence-name',default='compiled-material')
    args=parser.parse_args();app=args.app.resolve();directory='material-suite' if args.evidence_name=='compiled-material' else args.evidence_name
    runtime=Path('.agent-runtime/reference-model')/directory;runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model')/directory;output.mkdir(parents=True,exist_ok=True)
    library=app.parent/'lib/libfour_phase_fracture-opt.so.0';before=hashlib.sha256(library.read_bytes()).hexdigest()
    cases=[('mixed',{}),('compression',{'F':np.diag([.95,.98,1.])}),
           ('intact',{'d':0.}),('repeated_stretches',{'F':np.diag([1.04,1.04,1.]),'d':.65}),
           ('full_damage',{'d':1.,'F':np.diag([1.1,1.03,1.])}),
           ('nonuniform',{'q':[.12,-.08,0.],'pw_gradient':[.1,.02,0.],'saturation_gradient':[.05,-.03,0.]}),
           ('three_dimensional',{'F':[[1.08,.04,-.02],[-.02,.98,.03],[.01,-.02,1.04]],'q':[.08,-.04,.03]})]
    angle=.6;cases.append(('rotation',{'F':[[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]]}))
    single=Data(G=np.array([3.,0]),K=np.array([8.,0]),Ks=np.array([8/.3,1.]),phi0=np.array([.8,0]),
                fluid_bulk=np.array([4.,0]),capillary_offset=0,capillary_curvature=0)
    single.Gc[0]=.04;single.ell[0]=.6;single.shape[0]=1.01
    cases.append(('single_solid_single_water',{'data':single,'saturation':0.}))
    equal=Data(G=np.array([1.2,1.8]),K=np.array([3.2,4.8]),Ks=np.array([8/.3,8/.3]),phi0=np.array([.32,.48]),
               rho0=np.array([2.,2.,.8,1.2]),fluid_bulk=np.array([4.,0]),Gc=np.array([.04,.04]),
               ell=np.array([.6,.6]),shape=np.array([1.01,1.01]),capillary_offset=0,capillary_curvature=0)
    cases.append(('equivalent_two_solids',{'data':equal,'saturation':0.}))
    changed_mass=Data(mass=np.array([.55,.8]))
    cases.append(('noncalibrated_phase_masses',{'data':changed_mass}))
    factor=np.array([.7,1.3])
    renamed=replace(changed_mass,G=changed_mass.G*factor,K=changed_mass.K*factor,phi0=changed_mass.phi0*factor)
    cases.append(('calibration_rescaled',{'data':renamed}))
    cases += [('fixed_absent_A',{'data':Data(mass=np.array([0.,.9]))}),
              ('fixed_absent_B',{'data':Data(mass=np.array([.8,0.])),'q':[.1,-.07,0.]}),
              ('suction',{'F':np.eye(3),'pw':-.3})]
    records=[];observed={}
    for name,options in cases:
        deck=runtime/(name+'.i');expected=generate(deck,**options);base=output/name
        with (runtime/(name+'.log')).open('w') as log:
            subprocess.run([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],env=dict(os.environ,LD_PRELOAD=str(library)),stdout=log,stderr=subprocess.STDOUT,check=True)
        row=list(csv.DictReader((base.with_suffix('.csv')).open()))[-1];values={k:float(row[k]) for k in expected};observed[name]=values
        errors={k:abs(values[k]-v)/max(1.,abs(v)) for k,v in expected.items()}
        if max(errors.values())>2e-6:raise AssertionError((name,sorted(errors.items(),key=lambda item:-item[1])[:5]))
        records.append({'case':name,'maximum_scaled_defect':max(errors.values()),'component_defects':errors,
                        'input':str(deck),'input_sha256':hashlib.sha256(deck.read_bytes()).hexdigest()})
        print(name,max(errors.values()),flush=True)
    keys=['fracture_J','fracture_reference_energy','fracture_damage_force','fracture_water_fraction','fracture_water_reference_mass']
    keys += [f'fracture_P{i}{j}' for i in range(3) for j in range(3)]
    equivalent=max(abs(observed['single_solid_single_water'][key]-observed['equivalent_two_solids'][key]) for key in keys)
    assert equivalent<5e-12,equivalent
    calibration=max(abs(observed['noncalibrated_phase_masses'][key]-observed['calibration_rescaled'][key]) for key in keys)
    assert calibration<5e-12,calibration
    result={'scope':'compiled constitutive material, not coupled PDE/propagation','cases':records,
            'same_material_two_solid_reduction_defect':equivalent,'calibration_relabeling_defect':calibration,
            'library_sha256':before,'library_unchanged_during_run':before==hashlib.sha256(library.read_bytes()).hexdigest(),'app_sha256':hashlib.sha256(app.read_bytes()).hexdigest(),
            'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
              [app.parent/'src/materials/ADReferenceDamageEnergy.C',app.parent/'include/utils/ReferenceDamageConstitutive.h']+[Path('validation/reference_model')/name for name in ('model.py','generate_material_probe.py','verify_material.py')]}}
    target=Path('validation/evidence/reference-model');target.mkdir(parents=True,exist_ok=True)
    assert result['library_unchanged_during_run']
    (target/(args.evidence_name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print('Passed',len(records),'compiled cases; equivalent-solids defect',equivalent)

if __name__=='__main__':main()
