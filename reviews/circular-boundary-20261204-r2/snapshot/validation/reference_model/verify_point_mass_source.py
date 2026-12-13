"""Reference point injection: shared EG rows, interface ownership and complete entropy source."""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess
import numpy as np
from netCDF4 import Dataset,chartostring
from input_file import block,section


def generate(path,point,include_sensor_source=True,trace_form='legacy_single_owner',reverse_numbering=False):
    variables={'c':{'initial_condition':1},'cell':{'family':'MONOMIAL','order':'CONSTANT'},'gauge':{'family':'SCALAR','order':'FIRST'}}
    aux={'saturation':{'initial_condition':.25},'saturation_cell':{'family':'MONOMIAL','order':'CONSTANT'},'R':{'family':'MONOMIAL','order':'CONSTANT'}}
    mats={'constants':{'type':'ADGenericConstantMaterial','prop_names':"'fracture_J density porosity'",'prop_values':"'1 1 1'"},
        'flux':{'type':'ADGenericFunctionVectorMaterial','prop_names':'negative_flux','prop_values':"'0 0 0'"},
        'speed':{'type':'GenericFunctionVectorMaterial','prop_names':'speed','prop_values':"'1 0 0'"},
        'mass':{'type':'ADParsedMaterial','property_name':'mass','coupled_variables':"'c cell'",'expression':"'c+cell'"}}
    user={'source':{'type':'ReferenceEGPointMassSource','point':"'"+' '.join(map(str,point))+"'",'function':'2','point_trace':trace_form,'execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}}
    coupled={'saturation':'saturation','saturation_enrichment':'saturation_cell','negative_mass_flux':'negative_flux','density':'density','porosity':'porosity','wave_speed':'speed'}
    user['jumps']=dict(coupled,type='ReferenceEGFluxJumpIndicator',execute_on="'INITIAL TIMESTEP_END'",force_preaux='true')
    sensor=dict(coupled,type='ReferenceEGEntropyViscosityAux',variable='R',reference_mass='mass',entropy_spread='spread',flux_jump_indicator='jumps',quantity='residual',execute_on="'INITIAL TIMESTEP_END'")
    if include_sensor_source:sensor['point_mass_sources']='source'
    kernels={}
    for row,other in [('c','cell'),('cell','c')]:
        kernels[row]={'type':'ADTimeDerivative','variable':row}
        kernels[row+'_cross']={'type':'ADCoupledTimeDerivative','variable':row,'v':other}
    kernels['gauge']={'type':'ScalarLagrangeMultiplier','variable':'cell','lambda':'gauge'}
    posts={'spread':{'type':'ReferenceEGEntropySpread','saturation':'saturation','saturation_enrichment':'saturation_cell','execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'},
        'enrichment':{'type':'ElementIntegralVariablePostprocessor','variable':'cell','execute_on':"'INITIAL LINEAR TIMESTEP_END'"},
        'mass':{'type':'ADElementIntegralMaterialProperty','mat_prop':'mass','execute_on':"'INITIAL TIMESTEP_END'"}}
    pointkernels={row:{'type':'ReferenceEGPointMassInjection','variable':row,'source':'source'} for row in ('c','cell')}
    text='[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 2\n  ny = 2\n  elem_type = QUAD9\n[]\n'
    if reverse_numbering:
        text=section('Mesh',[block('base',{'type':'GeneratedMeshGenerator','dim':2,'nx':2,'ny':2,'elem_type':'QUAD9'}),
            block('rotate',{'type':'TransformGenerator','input':'base','transform':'ROTATE','vector_value':"'180 0 0'"}),
            block('translate',{'type':'TransformGenerator','input':'rotate','transform':'TRANSLATE','vector_value':"'1 1 0'"})])
    for title,objects in (('Variables',variables),('AuxVariables',aux),('Materials',mats),('UserObjects',user),('AuxKernels',{'R':sensor}),('Kernels',kernels),('DiracKernels',pointkernels),('ScalarKernels',{'gauge':{'type':'AverageValueConstraint','variable':'gauge','pp_name':'enrichment','value':0}}),('Postprocessors',posts)):
        text+=section(title,[block(n,p) for n,p in objects.items()])
    text+='[Executioner]\n  type = Transient\n  scheme = implicit-euler\n  dt = .1\n  end_time = .2\n  solve_type = NEWTON\n  nl_abs_tol = 1e-12\n  petsc_options_iname = \'-ksp_type -pc_type\'\n  petsc_options_value = \'preonly lu\'\n  [Quadrature]\n    order = FIFTH\n  []\n[]\n[Outputs]\n  exodus = true\n  csv = true\n[]\n';path.write_text(text)


def audit(base,point,include_source,trace_form='legacy_single_owner'):
    with Dataset(base.with_suffix('.e')) as mesh:
        names=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
        conn=np.asarray(mesh['connect1'][:])-1;xy=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T[conn]
        c=np.asarray(mesh[f'vals_nod_var{names.index("c")+1}'][:])[:,conn]
        cell=np.asarray(mesh[f'vals_elem_var{en.index("cell")+1}eb1'][:]);R=np.asarray(mesh[f'vals_elem_var{en.index("R")+1}eb1'][:])
        time=np.asarray(mesh['time_whole'][:]);ids=np.asarray(mesh['elem_num_map'][:])-1
    candidates=np.flatnonzero(np.all((np.array(point[:2])>=xy.min(axis=1)-1e-12)&(np.array(point[:2])<=xy.max(axis=1)+1e-12),axis=1))
    owner=candidates[np.argmin(ids[candidates])];Q=np.zeros(4)
    Q[candidates if trace_form=='arithmetic' else [owner]]=2/len(candidates) if trace_form=='arithmetic' else 2
    # CG1 interpolation from each rectangular element's four corners.
    nodes,weights=np.polynomial.legendre.leggauss(3);weights=weights/2
    samples=[];qw=[]
    for i,xi in enumerate(nodes):
        for j,eta in enumerate(nodes):
            shape=np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
            samples.append(np.einsum('j,tej->te',shape,c[:,:,:4])+cell);qw.append(weights[i]*weights[j])
    mass=np.array(samples).transpose(1,2,0);qw=np.array(qw);average=mass@qw
    np.testing.assert_allclose(average.sum(axis=1)*.25,1+2*time,rtol=0,atol=1e-12)
    rates=np.zeros_like(mass);rates[1:]=np.diff(mass,axis=0)/np.diff(time)[:,None,None]
    derivative=.5/(.25*.75+1e-4)
    expected=abs(rates-(Q[None,:,None]/.25 if include_source else 0))*derivative
    np.testing.assert_allclose(R,expected@qw,rtol=1e-11,atol=2e-11)
    np.testing.assert_allclose(np.diff(average,axis=0)*.25/np.diff(time)[:,None],np.broadcast_to(Q,(len(time)-1,len(Q))),rtol=0,atol=2e-12)
    if include_source:
        np.testing.assert_allclose(R[0],Q/.25*derivative,rtol=0,atol=2e-12)
        assert np.count_nonzero(R[0]>1e-9)==(len(candidates) if trace_form=='arithmetic' else 1)
    else:assert np.max(abs(R[0]))<1e-12
    return {'owner_element_id':int(ids[owner]),'containing_elements':len(candidates),'maximum_global_inventory_defect':float(np.max(abs(average.sum(axis=1)*.25-1-2*time))),
        'maximum_sensor_reconstruction_defect':float(np.max(abs(R-expected@qw))),'initial_detected_source_total':float(R[0].sum()*.25/derivative)}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--ranks',type=int,nargs='+',default=[1,2]);args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model/point-source');runtime.mkdir(parents=True,exist_ok=True)
    out=Path('build/reference-model/point-source');out.mkdir(parents=True,exist_ok=True);records=[]
    library=Path('moose_app/lib/libfour_phase_fracture-opt.so.0');before=hashlib.sha256(library.read_bytes()).hexdigest()
    for ranks in args.ranks:
        for name,point,include in [('interior',[.2,.3,0],True),('face',[.5,.3,0],True),('vertex',[.5,.5,0],True),('omitted_source_control',[.5,.5,0],False)]:
            label=name+f'-mpi{ranks}';path=runtime/(label+'.i');base=out/label;generate(path,point,include)
            command=['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)]
            if ranks>1:command=['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--','mpiexec','-n',str(ranks)]+command
            with (runtime/(label+'.log')).open('w') as log:subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
            record=dict(case=name,mpi_ranks=ranks,point=point,sensor_source_included=include,input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),**audit(base,point,include));records.append(record);print(record,flush=True)
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    Path('validation/evidence/reference-model/point-mass-source.json').write_text(json.dumps({'scope':'numerical EG mass storage and point source, with shared row ownership and complete detector source; not a constitutive/PDE fracture check','cases':records,'library_sha256':before,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2)+'\n')
    print('Passed point mass inventory, unique interface/vertex ownership and independent detector source reconstruction.')

if __name__=='__main__':main()
