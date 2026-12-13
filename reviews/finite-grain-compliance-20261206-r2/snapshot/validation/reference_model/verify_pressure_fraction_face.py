"""Constant-pressure discontinuous-fraction patch with a missing-face negative control."""
from pathlib import Path
import csv,hashlib,json,subprocess
from fixed_channel import generate
from input_file import block,section


def main():
    runtime=Path('.agent-runtime/reference-model/pressure-face');runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model/pressure-face');output.mkdir(parents=True,exist_ok=True)
    records=[]
    for corrected in (False,True):
        name='corrected' if corrected else 'missing-face-negative-control'
        path=runtime/(name+'.i');generate(path,fraction=.75,phases=('g','w'),cells=4)
        text=path.read_text().replace('initial_condition = 0\n  []\n  [sg]','initial_condition = .3\n  []\n  [sg]')
        # Cellwise saturation is .25 on the left and .75 on the right.
        text=text.replace('  [sg]\n    initial_condition = 0.25','  [sg]\n    initial_condition = 0.25')
        text=text.replace('[Functions]', '[Functions]')
        text=text.replace('[Materials]',section('Functions',[block('cell_jump',{'type':'ParsedFunction','expression':"'if(x<.5,0,.5)'"})])+section('ICs',[block('cell_jump',{'type':'FunctionIC','variable':'saturation_cell','function':'cell_jump'})])+'[Materials]')
        text=text.replace('[AuxVariables]\n','[AuxVariables]\n'+block('saturation_cell',{'family':'MONOMIAL','order':'CONSTANT'})+'\n')
        text=text.replace('    gas_saturation = sg','    gas_saturation = sg\n    saturation_enrichment = saturation_cell')
        text=text.replace("velocity = 'zero qg'","velocity = qg").replace("velocity = 'zero qw'","velocity = qw")
        text=text.replace("solid_velocity = 'zero vs'","solid_velocity = zero")
        text=text.replace('relative_volume_flux_form = true','relative_volume_flux_form = false')
        text=text.replace("mean_pressure_gradient = '0 -1 0'","mean_pressure_gradient = '0 0 0'")
        text=text.replace('fracture_momentum_local_g_1','fracture_momentum_local_g_0').replace('fracture_momentum_gradient_g_1','fracture_momentum_gradient_g_0')
        text=text.replace('fracture_momentum_local_w_1','fracture_momentum_local_w_0').replace('fracture_momentum_gradient_w_1','fracture_momentum_gradient_w_0')
        # Pressure must be nonzero for the patch; exact velocity remains zero.
        text=text.replace('  [pw]\n    initial_condition = 0','  [pw]\n    initial_condition = .3')
        if corrected:
            text+=section('DGKernels',[block('pressure_'+f,{'type':'ADFracturePressureFractionFace','variable':'q'+f,'component':0,'pressure':'fracture_pressure_'+f,'fraction':'fracture_'+kind+'_fraction'}) for f,kind in (('g','gas'),('w','water'))])
        path.write_text(text)
        with (runtime/(name+'.log')).open('w') as log:
            subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(output/name)],stdout=log,stderr=subprocess.STDOUT,check=True)
        row={k:float(v) for k,v in list(csv.DictReader((output/(name+'.csv')).open()))[-1].items()}
        heat=row['heating_g']+row['heating_w']
        if corrected:
            assert heat<1e-20 and max(abs(row['flux_'+f]) for f in ('g','w'))<1e-11,row
        else:assert abs(heat-.050625)<1e-10,(heat,row)
        records.append({'case':name,'integrated_velocity_g':row['flux_g'],'integrated_velocity_w':row['flux_w'],'total_viscous_heating':heat,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    receipt={'scope':'momentum-only constant-pressure patch across a DG fraction jump, with negative control omitting reversible face work','records':records,'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/pressure-fraction-face.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Passed constant-pressure fraction-jump patch; omitted-face negative control produces predicted artificial heating.')

if __name__=='__main__':main()
