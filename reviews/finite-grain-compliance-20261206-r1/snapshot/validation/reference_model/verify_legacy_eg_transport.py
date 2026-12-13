"""Legacy EG scale from actual flow coefficients, independently reconstructed quadratic rates."""
from pathlib import Path
import csv,hashlib,json,subprocess
import numpy as np
from input_file import block,section


def apparent(mu,stretch,cutoff,smooth):
    scale=max(stretch,cutoff)/(max(stretch,cutoff)-1)
    if smooth and stretch>1:
        opening=stretch-1;critical=cutoff-1
        if opening<2*critical:scale=(opening**2+4*cutoff*critical)/(opening**2+4*critical**2)
        else:scale=stretch/opening
    return mu*scale**3


def hessian(inverse,h,drag,shear):
    waves=[inverse.T@e/h for e in np.eye(3)[:2]]
    def rate(q):
        value=drag*np.dot(q,q)/2
        for k in waves:
            gradient=np.outer(q,k);D=(gradient+gradient.T)/2;D-=np.eye(3)*np.trace(D)/3
            value+=shear*np.sum(D*D)
        return value
    eye=np.eye(3)
    return np.array([[(rate(eye[i]+eye[j])-rate(eye[i]-eye[j]))/2 for j in range(3)] for i in range(3)])


def generate(path,stretch,smooth,damage,fraction=.25,rotate=False):
    F=np.diag([stretch,1.,1.]);q=np.array([.13,-.04,0.]);s=.25;porosity=fraction/s
    if rotate:
        a=.45;R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);F=R@F;q=R@q
    J=np.linalg.det(F);inverse=np.linalg.inv(F);mu=.2;kappa=.03;kr=s*s+1e-4;rho=.8;h=.7
    aux={name:{'initial_condition':v} for name,v in [('zero',0),('q0',q[0]),('q1',q[1]),('fraction',fraction),('damage',damage)]}
    mats={'constants':{'type':'ADGenericConstantMaterial','prop_names':"'fracture_J mass fracture_drag_weight fracture_shear_weight stretch porosity log_sensitivity kr'",
        'prop_values':"'"+' '.join(map(str,[J,J*rho*fraction,.3,.7,stretch,porosity,2*s/kr,kr]))+"'"},
        'inverse':{'type':'ADGenericConstantRankTwoTensor','tensor_name':'fracture_F_inverse','tensor_values':"'"+' '.join(map(str,inverse.ravel(order='F')))+"'"},
        'flow':{'type':'ADFractureFluidBalance','phase':'g','velocity':"'q0 q1'",'solid_velocity':"'zero zero'",'damage':'damage','mass_property':'mass','fraction':'fraction','pressure':'zero',
            'viscosity':mu,'permeability':kappa,'relative_permeability':'kr','include_inertia':'false','relative_volume_flux_form':'true','brinkman_shear':'wilson_landis_flux_gradient',
            'minimum_open_stretch':1.02,'smooth_viscosity_scaling':str(smooth).lower(),'wilson_landis_drag_exponent':4,'apparent_viscosity_stretch':'stretch'},
        'transport':{'type':'ReferenceEGLegacyFluxTransport','prefix':'eg','density':'fracture_intrinsic_density_g','porosity':'porosity','negative_volume_flux':'fracture_volume_gradient_g',
            'drag_coefficient':'fracture_flow_drag_coefficient_g','shear_coefficient':'fracture_flow_shear_coefficient_g','log_mobility_sensitivity':'log_sensitivity'}}
    kernels={};post={}
    for prop in ('mobility','resistance'):
        for i in range(3):
            for j in range(3):
                name=f'{prop}{i}{j}';aux[name]={'family':'MONOMIAL','order':'CONSTANT'}
                kernels[name]={'type':'ADMaterialRankTwoTensorAux','variable':name,'property':'eg_'+prop,'i':i,'j':j,'execute_on':'INITIAL'}
    for i in range(3):
        name=f'speed{i}';aux[name]={'family':'MONOMIAL','order':'CONSTANT'};kernels[name]={'type':'MaterialRealVectorValueAux','variable':name,'property':'eg_speed','component':i,'execute_on':'INITIAL'}
    for name in kernels:post[name]={'type':'ElementAverageValue','variable':name,'execute_on':'INITIAL'}
    for name,prop in [('drag','fracture_flow_drag_coefficient_g'),('shear','fracture_flow_shear_coefficient_g'),('viscosity','fracture_flow_viscosity_g')]:post[name]={'type':'ADElementAverageMaterialProperty','mat_prop':prop,'execute_on':'INITIAL'}
    text=f'[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 1\n  ny = 1\n  xmax = {h}\n  ymax = {h}\n  elem_type = QUAD9\n[]\n[Problem]\n  solve = false\n[]\n'
    for title,objects in [('AuxVariables',aux),('Materials',mats),('AuxKernels',kernels),('Postprocessors',post)]:text+=section(title,[block(n,p) for n,p in objects.items()])
    text+='[Executioner]\n  type = Steady\n[]\n[Outputs]\n  csv = true\n[]\n';path.write_text(text)
    viscosity=apparent(mu,stretch,1.02,smooth);drag=mu*(1-damage)**4/(kappa*kr);shear=viscosity*damage**2
    D=hessian(inverse,h,drag,shear);M=J*rho*inverse@np.linalg.solve(D,inverse.T)
    # Differentiate the independently reconstructed rate response at fixed pressure gradient.
    drive=D@q;ds=1e-5;response=[]
    for step in (ds,-ds):
        changed_drag=mu*(1-damage)**4/(kappa*((s+step)**2+1e-4));response.append(np.linalg.solve(hessian(inverse,h,changed_drag,shear),drive))
    speed=inverse@(response[0]-response[1])/(2*ds*porosity)
    return dict(resistance=D,mobility=M,speed=speed,drag=drag,shear=shear,viscosity=viscosity)


def main():
    runtime=Path('.agent-runtime/reference-model/legacy-eg-transport');runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model/legacy-eg-transport');output.mkdir(parents=True,exist_ok=True);records=[];observed={}
    cases=[(f'{"smooth" if smooth else "cutoff"}-{stretch:g}'.replace('.','p'),dict(stretch=stretch,smooth=smooth,damage=.35)) for smooth in (False,True) for stretch in (.99,1.01,1.02,1.04,1.08)]
    cases += [('darcy',dict(stretch=1.02,smooth=True,damage=0)),('open',dict(stretch=1.02,smooth=True,damage=1)),('dilute_open',dict(stretch=1.02,smooth=True,damage=1,fraction=1e-6)),('rotated',dict(stretch=1.02,smooth=True,damage=.35,rotate=True))]
    library=Path('moose_app/lib/libfour_phase_fracture-opt.so.0');before=hashlib.sha256(library.read_bytes()).hexdigest()
    for name,params in cases:
        path=runtime/(name+'.i');base=output/name;expected=generate(path,**params)
        with (runtime/(name+'.log')).open('w') as log:subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
        row={k:float(v) for k,v in list(csv.DictReader(base.with_suffix('.csv').open()))[-1].items()};values={}
        for prop in ('resistance','mobility'):
            values[prop]=np.array([[row[f'{prop}{i}{j}'] for j in range(3)] for i in range(3)]);np.testing.assert_allclose(values[prop],expected[prop],rtol=2e-11,atol=1e-11)
        speed=np.array([row[f'speed{i}'] for i in range(3)]);np.testing.assert_allclose(speed,expected['speed'],rtol=2e-5,atol=2e-8)
        for prop in ('drag','shear','viscosity'):np.testing.assert_allclose(row[prop],expected[prop],rtol=2e-12,atol=1e-11)
        assert np.linalg.eigvalsh(values['mobility']).min()>0
        observed[name]=values
        record={'case':name,'parameters':params,'maximum_scaled_tensor_defect':max(float(np.linalg.norm(values[k]-expected[k])/max(1,np.linalg.norm(expected[k]))) for k in values),'speed_scaled_defect':float(np.linalg.norm(speed-expected['speed'])/max(1,np.linalg.norm(expected['speed']))),'evaluated_apparent_viscosity':row['viscosity'],'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()};records.append(record);print(record,flush=True)
    np.testing.assert_allclose(observed['open']['mobility'],observed['dilute_open']['mobility'],rtol=1e-12,atol=1e-12)
    np.testing.assert_allclose(observed['smooth-1p02']['mobility'],observed['rotated']['mobility'],rtol=1e-12,atol=1e-12)
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    Path('validation/evidence/reference-model/legacy-eg-transport.json').write_text(json.dumps({'scope':'named legacy-flow numerical scale using actual production flow coefficients, not active intrinsic shear; independent quadratic-rate and fixed-driving-force differentiation','cases':records,'open_fraction_independence':'passed','library_sha256':before,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2)+'\n')
    print('Passed actual legacy coefficient, apparent viscosity, numerical tensor, response and fraction/rotation limits.')

if __name__=='__main__':main()
