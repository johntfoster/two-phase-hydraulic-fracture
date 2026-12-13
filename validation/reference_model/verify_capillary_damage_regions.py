"""Verify capillary pressure in intact, damaged and fully fractured material.

Use the actual nonzero-capillary physical data with the active finite mineral
compliance. Prescribed finite-deformation material states verify the pressure
gap across damage; these checks do not establish transport or opening resolution.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import time

import numpy as np

from fracture_case_data import CaseData,Scales
from generate_one_solid_probe import one_solid_probe
from verify_intrinsic_pressure_work_reader import sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True);parser.add_argument('--app',required=True,type=Path)
    parser.add_argument('--physical-data-json',required=True,type=Path)
    args=parser.parse_args()
    data_si=CaseData(**json.loads(args.physical_data_json.read_text()))
    assert data_si.capillary_curvature>0
    scales=Scales();data=data_si.nondimensional(scales).reference_data()
    beta=1/data.Ks[0]
    E=Path('validation/evidence/reference-model');output=E/(args.name+'.json')
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False)
    build=Path('build/reference-model')/args.name;build.mkdir(exist_ok=False)
    assert not output.exists()
    app=args.app.resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    F=np.array([[1.02,.01,0],[0,1.005,0],[0,0,1.]])
    paths=[Path(__file__),args.physical_data_json,app,library,
        Path('validation/reference_model/fracture_case_data.py'),
        Path('validation/reference_model/generate_one_solid_probe.py'),
        Path('validation/reference_model/generate_material_probe.py')]
    records=[]
    for damage in (0.,.5,1.):
        for saturation in (.1,.25,.7):
            name=f'd{damage:g}-sg{saturation:g}';deck=runtime/(name+'.i');log=runtime/(name+'.log');base=build/name
            one_solid_probe(deck,F=F,d=damage,pw=0.,saturation=saturation,data=data)
            text=deck.read_text();marker='    type = ADReferenceDamageEnergy\n';assert text.count(marker)==1
            deck.write_text(text.replace(marker,marker+f'    beta_s = {beta:.17g}\n'))
            observed={}
            with log.open('x') as stream:
                child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],
                    stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
                while child.poll() is None:
                    try:
                        loaded={str(Path(v.split()[-1]).resolve()) for v in
                            Path('/proc',str(child.pid),'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                        if loaded:observed={p:sha(p) for p in loaded}
                    except FileNotFoundError:pass
                    time.sleep(.02)
            assert child.returncode==0 and observed=={str(library):sha(library)},log
            csv_path=Path(str(base)+'.csv')
            row=list(csv.DictReader(csv_path.open()))[-1]
            pg,pw=float(row['fracture_pressure_g']),float(row['fracture_pressure_w'])
            expected=data.capillary_curvature*saturation;error=abs(pg-pw-expected)
            assert error<2e-12*expected+1e-18,(name,error)
            assert min(float(row[k]) for k in ('fracture_gas_fraction','fracture_water_fraction'))>0
            records.append(dict(damage=damage,gas_saturation=saturation,
                region='intact_matrix' if damage==0 else 'fully_damaged_fracture' if damage==1 else 'transition',
                measured_pressure_gap_Pa=(pg-pw)*scales.pressure,expected_pressure_gap_Pa=expected*scales.pressure,
                absolute_pressure_gap_error_nd=error,mapped_libraries=observed))
            paths += [deck,log,csv_path]
            print(name,(pg-pw)*scales.pressure,flush=True)
    damage_errors=[]
    for S in (.1,.25,.7):
        gaps=[r['measured_pressure_gap_Pa'] for r in records if r['gas_saturation']==S]
        error=max(gaps)-min(gaps);assert error<1e-8;damage_errors.append(error)
    result=dict(passed=True,scope=__doc__,records=records,
        capillary_curvature_SI=data_si.capillary_curvature,beta_s_nd=beta,
        maximum_pressure_gap_variation_with_damage_Pa=max(damage_errors),
        capillary_pressure_retained_at_full_damage=True,
        capillary_energy_per_mixture_volume='porosity times gamma(S_g); no damage degradation factor',
        coupled_regional_transport_or_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':main()
