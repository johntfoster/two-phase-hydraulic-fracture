"""Coupled EG/EV fracture Jacobian at a smooth finite-strain state with frozen damage."""
from pathlib import Path
import hashlib,json,re,subprocess
from netCDF4 import Dataset,chartostring
import numpy as np
from fracture_injection import generate
from input_file import block


def main():
    path=Path('.agent-runtime/reference-model/fracture-eg-ev-smooth-jacobian.i');base=Path('build/reference-model/fracture-eg-ev-smooth-jacobian')
    generate(path,cells=2,gas=.25,freeze=True,dt=.01,end=.02,rate=.01,condensed=True)
    text=path.read_text()
    functions=''.join(block('initial_'+u,{'type':'ParsedFunction','expression':expression}) for u,expression in [('ux',"'.01*x+.002*y'"),('uy',"'-.003*x+.02*y'")])
    text=text.replace('[Functions]\n','[Functions]\n'+functions)
    initials=''.join(block('initial_'+u,{'type':'FunctionIC','variable':u,'function':'initial_'+u}) for u in ('ux','uy'))
    text=text.replace('[ICs]\n','[ICs]\n'+initials)
    before,bc=text.split('[BCs]',1)
    for u in ('ux','uy'):
        pattern=r'(  \['+u+r'\]\n)(.*?)(  \[\])'
        match=re.search(pattern,bc,re.S);assert match
        replacement=block(u,{'type':'FunctionDirichletBC','variable':u,'boundary':"'left right top bottom'",'function':'initial_'+u}).rstrip()
        bc=bc[:match.start()]+replacement+bc[match.end():]
    text=before+'[BCs]'+bc
    text=text.replace('  nl_max_its = 30',"  nl_max_its = 30\n  petsc_options = '-snes_test_jacobian'");path.write_text(text)
    log=path.with_suffix('.log');library=Path('moose_app/lib/libfour_phase_fracture-opt.so.0');before=hashlib.sha256(library.read_bytes()).hexdigest()
    with log.open('w') as stream:subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=stream,stderr=subprocess.STDOUT,check=True)
    errors=[float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',log.read_text())]
    assert errors and max(errors)<2e-6,errors
    with Dataset(base.with_suffix('.e')) as mesh:
        names=list(chartostring(mesh['name_elem_var'][:]));values={n:np.asarray(mesh[f'vals_elem_var{names.index(n)+1}eb1'][:]) for n in ('entropy_viscosity','pressure_cell','saturation_cell')}
    assert values['entropy_viscosity'].max()>0
    assert np.ptp(values['pressure_cell'][-1])>0 and np.ptp(values['saturation_cell'][-1])>0
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    Path('validation/evidence/reference-model/eg-transport-jacobian.json').write_text(json.dumps({'scope':'coupled finite constitutive, physical Brinkman, centered EG pressure penalty and frozen entropy diffusion Jacobian; damage held fixed and initial strain strictly tensile to avoid the split switch',
        'relative_Frobenius_defects':errors,'maximum_prepared_entropy_viscosity':float(values['entropy_viscosity'].max()),
        'final_pressure_enrichment_range':float(np.ptp(values['pressure_cell'][-1])),'final_saturation_enrichment_range':float(np.ptp(values['saturation_cell'][-1])),
        'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'library_sha256':before},indent=2)+'\n')
    print('Passed coupled EG/EV smooth-state Jacobian:',errors)

if __name__=='__main__':main()
