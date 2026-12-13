"""Compiled EG Brinkman pressure weight against a Fourier-rate Hessian and response derivative."""
from pathlib import Path
import csv,hashlib,json,subprocess
import numpy as np
from input_file import block,section


def kr(s):return s*s+1e-4


def rate_hessian(F,dim,h,mu,permeability,drag,shear,porosity,s):
    fraction=porosity*s
    waves=[np.linalg.solve(F.T,np.eye(3)[i])/h for i in range(dim)]
    def rate(q):
        value=.5*mu*drag/(permeability*kr(s))*np.dot(q,q)
        for k in waves:
            gradient=np.outer(q,k);symmetric=(gradient+gradient.T)/2
            deviator=symmetric-np.eye(3)*np.trace(symmetric)/3
            value+=mu*shear/fraction*np.sum(deviator**2)
        return value
    eye=np.eye(3)
    return np.array([[(rate(eye[i]+eye[j])-rate(eye[i]-eye[j]))/2 for j in range(3)] for i in range(3)])


def generate(path,F,dim,h,mu,permeability,drag,shear,porosity,s,q):
    inverse=np.linalg.inv(F);J=np.linalg.det(F);rho=.8
    flux=-J*inverse@q
    materials={'constants':{'type':'ADGenericConstantMaterial',
        'prop_names':"'fracture_J density porosity fraction fracture_drag_weight fracture_shear_weight kr sensitivity'",
        'prop_values':"'"+' '.join(map(str,[J,rho,porosity,porosity*s,drag,shear,kr(s),2*s/kr(s)]))+"'"},
        'inverse':{'type':'ADGenericConstantRankTwoTensor','tensor_name':'fracture_F_inverse',
                   'tensor_values':"'"+' '.join(map(str,inverse.ravel(order='F')))+"'"},
        'flux':{'type':'ADGenericFunctionVectorMaterial','prop_names':'negative_flux',
                'prop_values':"'"+' '.join(map(str,flux))+"'"},
        'transport':{'type':'ReferenceEGBrinkmanTransport','prefix':'eg','density':'density',
            'porosity':'porosity','phase_fraction':'fraction','relative_permeability':'kr',
            'log_mobility_sensitivity':'sensitivity','negative_volume_flux':'negative_flux',
            'viscosity':mu,'permeability':permeability}}
    if shear==0:
        materials['darcy']=dict(materials['transport'],type='ReferenceEGDarcyTransport',prefix='darcy')
        materials['darcy'].pop('phase_fraction')
    aux={};kernels={};posts={}
    for prefix in ('eg',)+(('darcy',) if shear==0 else ()):
        for prop in ('mobility','resistance') if prefix=='eg' else ('mobility',):
            for i in range(3):
                for j in range(3):
                    name=f'{prefix}_{prop}{i}{j}';aux[name]={'family':'MONOMIAL','order':'CONSTANT'}
                    kernels[name]={'type':'ADMaterialRankTwoTensorAux','variable':name,'property':prefix+'_'+prop,'i':i,'j':j,'execute_on':'INITIAL'}
        for i in range(3):
            name=f'{prefix}_speed{i}';aux[name]={'family':'MONOMIAL','order':'CONSTANT'}
            kernels[name]={'type':'MaterialRealVectorValueAux','variable':name,'property':prefix+'_speed','component':i,'execute_on':'INITIAL'}
    for name in aux:posts[name]={'type':'ElementAverageValue','variable':name,'execute_on':'INITIAL'}
    text=f'[Mesh]\n  type = GeneratedMesh\n  dim = {dim}\n  nx = 1\n  ny = 1\n  xmax = {h}\n  ymax = {h}\n'
    if dim==3:text+=f'  nz = 1\n  zmax = {h}\n'
    text+=f'  elem_type = {"HEX27" if dim==3 else "QUAD9"}\n[]\n[Problem]\n  solve = false\n[]\n'
    for title,objects in (('AuxVariables',aux),('Materials',materials),('AuxKernels',kernels),('Postprocessors',posts)):
        text+=section(title,[block(n,p) for n,p in objects.items()])
    text+='[Executioner]\n  type = Steady\n[]\n[Outputs]\n  csv = true\n[]\n';path.write_text(text)
    return rho


def main():
    runtime=Path('.agent-runtime/reference-model/brinkman-transport');runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model/brinkman-transport');output.mkdir(parents=True,exist_ok=True)
    basic=dict(F=np.eye(3),dim=2,h=.7,mu=.3,permeability=.04,drag=.3,shear=.7,porosity=.4,s=.25,q=np.array([.13,-.07,0.]))
    cases=[('darcy',dict(shear=0,drag=1)),('open',dict(shear=1,drag=0)),
           ('dilute_open',dict(shear=1,drag=0,s=1e-6)),('pure_open',dict(shear=1,drag=0,s=1)),
           ('mixed',{}),('half_element',dict(h=.35)),
           ('deformed',dict(F=np.array([[1.2,.2,0],[-.1,.9,0],[0,0,1]]))),
           ('three_dimensional',dict(dim=3,F=np.array([[1.1,.1,-.03],[-.02,.9,.06],[.04,.01,1.04]]),q=np.array([.13,-.07,.03])))]
    a=.61;R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    deformed=cases[-2][1]['F'];cases.append(('rotated_deformed',dict(F=R@deformed,q=R@basic['q'])))
    records=[];observed={};library=Path('moose_app/lib/libfour_phase_fracture-opt.so.0');before=hashlib.sha256(library.read_bytes()).hexdigest()
    for name,changes in cases:
        p=dict(basic,**changes);path=runtime/(name+'.i');base=output/name;rho=generate(path,**p)
        with (runtime/(name+'.log')).open('w') as log:subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
        values={k:float(v) for k,v in list(csv.DictReader(base.with_suffix('.csv').open()))[-1].items()}
        D=np.array([[values[f'eg_resistance{i}{j}'] for j in range(3)] for i in range(3)])
        M=np.array([[values[f'eg_mobility{i}{j}'] for j in range(3)] for i in range(3)])
        speed=np.array([values[f'eg_speed{i}'] for i in range(3)]);inverse=np.linalg.inv(p['F'])
        args={k:v for k,v in p.items() if k!='q'};expected_D=rate_hessian(**args)
        np.testing.assert_allclose(D,expected_D,rtol=2e-12,atol=2e-10)
        expected_M=np.linalg.det(p['F'])*rho*inverse@np.linalg.solve(expected_D,inverse.T)
        np.testing.assert_allclose(M,expected_M,rtol=2e-12,atol=1e-12)
        # Hold the driving gradient fixed and solve the perturbed quadratic-rate response.
        drive=expected_D@p['q'];ds=min(1e-5,p['s']/10)
        perturbations=[]
        for step in (ds,-ds):perturbations.append(np.linalg.solve(rate_hessian(**dict(args,s=p['s']+step)),drive))
        expected_speed=inverse@(perturbations[0]-perturbations[1])/(2*ds*p['porosity'])
        np.testing.assert_allclose(speed,expected_speed,rtol=2e-6,atol=2e-8)
        eigen=np.linalg.eigvalsh(M);assert eigen.min()>0
        if p['shear']==0:
            for i in range(3):
                np.testing.assert_allclose(speed[i],values[f'darcy_speed{i}'],rtol=2e-12,atol=1e-13)
                for j in range(3):np.testing.assert_allclose(M[i,j],values[f'darcy_mobility{i}{j}'],rtol=2e-12,atol=1e-13)
        if p['drag']==0:np.testing.assert_allclose(speed,inverse@p['q']/(p['porosity']*p['s']),rtol=1e-12,atol=1e-12)
        observed[name]=(D,M,speed)
        record={'case':name,'resistance_relative_defect':float(np.linalg.norm(D-expected_D)/np.linalg.norm(expected_D)),
            'mobility_relative_defect':float(np.linalg.norm(M-expected_M)/np.linalg.norm(expected_M)),
            'speed_scaled_defect':float(np.linalg.norm(speed-expected_speed)/max(1,np.linalg.norm(expected_speed))),
            'minimum_mobility_eigenvalue':float(eigen.min()),'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        records.append(record);print(name,record,flush=True)
    for a,b in zip(observed['deformed'][1:],observed['rotated_deformed'][1:]):np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)
    np.testing.assert_allclose(observed['dilute_open'][1]/1e-6,observed['pure_open'][1],rtol=1e-12,atol=1e-12)
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    source=[Path(__file__),Path('moose_app/src/materials/ReferenceEGBrinkmanTransport.C'),Path('moose_app/include/materials/ReferenceEGBrinkmanTransport.h')]
    Path('validation/evidence/reference-model/brinkman-transport.json').write_text(json.dumps({'scope':'compiled numerical principal-symbol scale only; Fourier-rate Hessian and held-gradient finite-difference response, not full mixed-PDE stability','cases':records,'frame_invariance':'passed','open_fraction_scaling':'passed','library_sha256':before,'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in source}},indent=2)+'\n')
    print('Passed numerical Brinkman pressure/transport scale, Darcy/open limits and reference-frame invariance.')

if __name__=='__main__':main()
