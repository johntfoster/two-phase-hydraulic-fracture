"""Two intrinsic fluids in exact oblique slits on nonorthogonal quadratic meshes."""
from pathlib import Path
import csv,hashlib,json,subprocess
import numpy as np
from input_file import block,section


def generate(path,shear,cells):
    # x = xi + shear*eta, y = eta; slit coordinate xi = x-shear*y.
    norm=np.sqrt(1+shear**2);tangent=np.array([shear,1.])/norm
    variables={f'v{f}{a}':{'order':'SECOND'} for f in ('g','w') for a in ('x','y')}
    aux={'ux':{'order':'SECOND'},'uy':{'order':'SECOND'},'zero':{},'damage':{'initial_condition':1},'pw':{},'sg':{'initial_condition':.25}}
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'damage','pressure_w':'pw','gas_saturation':'sg',
        'G':"'0 0'",'K':"'0 0'",'K_s':"'1 1'",'reference_fraction':"'0 0'",'reference_density':"'2 2 1 1'",'fluid_bulk':"'0 0'",'toughness':"'.04 .06'",'length':"'.6 .8'",'degradation_shape':"'1.01 1.01'"}}
    functions={};kernels={};bcs={};post={};expected={}
    for f,kind,phi,mu in (('g','gas',.25,.2),('w','water',.75,1.)):
        materials['flow_'+f]={'type':'ADFractureFluidBalance','phase':f,'velocity':f"'v{f}x v{f}y'",'solid_velocity':"'zero zero'",'damage':'damage','mass_property':f'fracture_{kind}_reference_mass',
            'fraction_property':f'fracture_{kind}_fraction','fraction_gradient_property':f'fracture_{kind}_fraction_gradient','pressure_property':f'fracture_pressure_{f}',
            'viscosity':mu,'permeability':1,'relative_volume_flux_form':'false','include_inertia':'false','mean_pressure_gradient':"'"+' '.join(map(str,[-tangent[0],-tangent[1],0]))+"'"}
        for i,axis in enumerate(('x','y')):
            v='v'+f+axis
            functions[v]={'type':'ParsedFunction','expression':f"'{tangent[i]/(2*mu*norm**2):.17g}*(x-{shear}*y)*(1-x+{shear}*y)'"}
            kernels[v]={'type':'ADFractureWeakBalance','variable':v,'local':f'fracture_momentum_local_{f}_{i}','gradient':f'fracture_momentum_gradient_{f}_{i}'}
            bcs[v]={'type':'FunctionDirichletBC','variable':v,'function':v,'boundary':"'left right top bottom'"}
            post[v]={'type':'ElementIntegralVariablePostprocessor','variable':v}
        post['heat_'+f]={'type':'ADElementIntegralMaterialProperty','mat_prop':f'fracture_viscous_dissipation_{f}'}
        expected[f]={'flux':phi/(12*mu*norm**3),'heating':phi*2/(12*mu*norm**2)}
    mesh={'domain':{'type':'GeneratedMeshGenerator','dim':2,'nx':cells,'ny':2*cells,'ymax':2,'elem_type':'QUAD9'},
        'oblique':{'type':'ParsedNodeTransformGenerator','input':'domain','x_function':f"'x+{shear}*y'"}}
    text=''
    for title,entries in (('Mesh',mesh),('Variables',variables),('AuxVariables',aux),('Functions',functions),('Materials',materials),('Kernels',kernels),('BCs',bcs),('Postprocessors',post)):
        text+=section(title,[block(name,values) for name,values in entries.items()])
    text+='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
[]
'''
    path.write_text(text);return tangent,expected


def main():
    runtime=Path('.agent-runtime/reference-model/oblique');runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model/oblique');output.mkdir(parents=True,exist_ok=True);records=[]
    for shear,cells in ((0,3),(.5,3),(1,3),(1,6)):
        name=f'shear{shear:g}-n{cells}';path=runtime/(name+'.i');tangent,expected=generate(path,shear,cells)
        with (runtime/(name+'.log')).open('w') as log:
            subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(output/name)],stdout=log,stderr=subprocess.STDOUT,check=True)
        row={k:float(v) for k,v in list(csv.DictReader((output/(name+'.csv')).open()))[-1].items()};norm=np.sqrt(1+shear**2)
        for f in ('g','w'):
            flux=(row['v'+f+'x']*tangent[0]+row['v'+f+'y']*tangent[1])*(.25 if f=='g' else .75)/(2*norm)
            defect=abs(flux/expected[f]['flux']-1);heatdefect=abs(row['heat_'+f]/expected[f]['heating']-1)
            assert max(defect,heatdefect)<1e-9,(name,f,defect,heatdefect)
            records.append({'mesh_shear':shear,'cells_across':cells,'phase':f,'flux':flux,'exact_flux':expected[f]['flux'],'relative_flux_defect':defect,'relative_heating_defect':heatdefect,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    receipt={'scope':'fully developed oblique slits on nonorthogonal meshes with exact end velocity data, fixed fractions and intrinsic phase-volume-weighted shear; geometric patch, not a propagating diffuse fracture','records':records,'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/oblique-channels.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Passed both phases in aligned and oblique slits on nonorthogonal quadratic meshes.')

if __name__=='__main__':main()
