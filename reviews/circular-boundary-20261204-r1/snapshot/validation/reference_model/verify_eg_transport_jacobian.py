"""Coupled EG/EV fracture Jacobian at a smooth finite-strain state with frozen damage."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,os
from netCDF4 import Dataset,chartostring
import numpy as np
from fracture_injection import generate
from input_file import block


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--legacy',action='store_true');parser.add_argument('--printed-trace',action='store_true');parser.add_argument('--evidence-name');parser.add_argument('--app',default='moose_app/four_phase_fracture-opt');args=parser.parse_args()
    if args.printed_trace and not args.legacy:
        parser.error('--printed-trace requires --legacy')
    if args.printed_trace and not args.evidence_name:
        args.evidence_name='printed-wl-eg-transport-jacobian'
    name=args.evidence_name or ('fracture-eg-legacy-smooth-jacobian' if args.legacy else 'fracture-eg-ev-smooth-jacobian')
    path=Path('.agent-runtime/reference-model')/(name+'.i');base=Path('build/reference-model')/name
    generate(path,cells=2,gas=0 if args.legacy else .25,matched=args.legacy,freeze=True,dt=.01,end=.02,rate=.01,condensed=True)
    text=path.read_text()
    if args.printed_trace:
        assert 'brinkman_shear = wilson_landis_flux_gradient' in text
        assert 'type = ReferenceEGLegacyFluxTransport' in text
        text=text.replace('brinkman_shear = wilson_landis_flux_gradient',
            'brinkman_shear = wilson_landis_flux_gradient\n    wilson_landis_trace_form = printed_one_third')
        text=text.replace('type = ReferenceEGLegacyFluxTransport',
            'type = ReferenceEGLegacyFluxTransport\n    bulk_coefficient = fracture_flow_bulk_coefficient_w')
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
    log=path.with_suffix('.log');app=Path(args.app).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';before=hashlib.sha256(library.read_bytes()).hexdigest()
    with log.open('w') as stream:subprocess.run([str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],env=dict(os.environ,LD_PRELOAD=str(library)),stdout=stream,stderr=subprocess.STDOUT,check=True)
    errors=[float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',log.read_text())]
    assert errors and max(errors)<2e-6,errors
    with Dataset(base.with_suffix('.e')) as mesh:
        names=list(chartostring(mesh['name_elem_var'][:]));values={n:np.asarray(mesh[f'vals_elem_var{names.index(n)+1}eb1'][:]) for n in (('pressure_cell',) if args.legacy else ('entropy_viscosity','pressure_cell','saturation_cell'))}
    if not args.legacy:
        assert values['entropy_viscosity'].max()>0 and np.ptp(values['saturation_cell'][-1])>0
    assert np.ptp(values['pressure_cell'][-1])>0
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    Path('validation/evidence/reference-model',(args.evidence_name or ('legacy-eg-transport-jacobian' if args.legacy else 'eg-transport-jacobian'))+'.json').write_text(json.dumps({'scope':('single-water named legacy flow with actual apparent-viscosity EG pressure weight' if args.legacy else 'two-fluid intrinsic flow, centered EG and frozen entropy diffusion')+'; coupled finite constitutive Jacobian with damage fixed and strictly tensile initial strain',
        'printed_trace':args.printed_trace,'relative_Frobenius_defects':errors,'maximum_prepared_entropy_viscosity':0. if args.legacy else float(values['entropy_viscosity'].max()),
        'final_pressure_enrichment_range':float(np.ptp(values['pressure_cell'][-1])),'final_saturation_enrichment_range':None if args.legacy else float(np.ptp(values['saturation_cell'][-1])),
        'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'library_sha256':before},indent=2)+'\n')
    print('Passed coupled EG/EV smooth-state Jacobian:',errors)

if __name__=='__main__':main()
