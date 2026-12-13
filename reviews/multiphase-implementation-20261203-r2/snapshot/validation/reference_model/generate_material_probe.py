"""Generate production-material probes with independent scalar-energy expectations."""
from itertools import product
from pathlib import Path
import argparse
import numpy as np
from model import Data,properties,evaluate


def generate(path,F=None,d=.35,pw=.3,saturation=.25,data=None,q=None,pw_gradient=None,saturation_gradient=None):
    F=np.array([[1.08,.04,0],[-.02,.98,0],[0,0,1.]]) if F is None else np.array(F,dtype=float)
    data=data or Data()
    q=np.zeros(3) if q is None else np.array(q,dtype=float)
    pw_gradient=np.zeros(3) if pw_gradient is None else np.array(pw_gradient,dtype=float)
    saturation_gradient=np.zeros(3) if saturation_gradient is None else np.array(saturation_gradient,dtype=float)
    dim=3 if (np.linalg.norm(F[2,:]-[0,0,1])+np.linalg.norm(F[:,2]-[0,0,1])>0 or
              q[2]!=0 or pw_gradient[2]!=0 or saturation_gradient[2]!=0) else 2
    components=('x','y','z')[:dim]
    displacements=tuple('u'+axis for axis in components)
    vectors={'microstress':('fracture_microstress',np.zeros(3)),
             'gas_gradient':('fracture_gas_fraction_gradient',np.zeros(3)),
             'water_gradient':('fracture_water_fraction_gradient',np.zeros(3))}
    # Default Q2 integration is 3 Gauss points per direction, mapped to [0,1].
    points,weights=np.polynomial.legendre.leggauss(3);points=(points+1)/2;weights=weights/2
    expected={}
    for indices in product(range(3),repeat=dim):
        point=np.zeros(3);point[:dim]=points[list(indices)]
        weight=float(np.prod(weights[list(indices)]))
        local_d=d+np.dot(q,point);local_pw=pw+np.dot(pw_gradient,point)
        local_S=saturation+np.dot(saturation_gradient,point)
        row=properties(F,local_d,q,local_pw,local_S,data)
        h=1e-6
        for axis in range(dim):
            direction=np.eye(3)[axis]*h
            row['microstress_'+str(axis)]=(evaluate(F,local_d,q+direction,local_pw,local_S,data)['potential']-
                                           evaluate(F,local_d,q-direction,local_pw,local_S,data)['potential'])/(2*h)
            grads=[]
            for derivative,step in ((q[axis],('d',h)),(pw_gradient[axis],('pw',h)),(saturation_gradient[axis],('S',h))):
                if derivative==0:continue
                args=[local_d,local_pw,local_S];index={'d':0,'pw':1,'S':2}[step[0]]
                args[index]+=h;plus=evaluate(F,args[0],q,args[1],args[2],data)['fractions']
                args[index]-=2*h;minus=evaluate(F,args[0],q,args[1],args[2],data)['fractions']
                grads.append((plus-minus)*derivative/(2*h))
            grad=sum(grads,np.zeros(2))
            row['gas_gradient_'+str(axis)]=grad[0];row['water_gradient_'+str(axis)]=grad[1]
        for name,value in row.items():expected[name]=expected.get(name,0.)+weight*value
    lines=['[Mesh]','  type = GeneratedMesh',f'  dim = {dim}','  nx = 1','  ny = 1']
    if dim==3:lines+=['  nz = 1']
    lines += [f'  elem_type = {"QUAD9" if dim==2 else "HEX27"}','[]','[Problem]','  solve = false','[]','[AuxVariables]']
    fields={name:(0.,F[i,:]-np.eye(3)[i]) for i,name in enumerate(displacements)}
    fields.update({'damage':(d,q),'pw':(pw,pw_gradient),'sg':(saturation,saturation_gradient)})
    if data.mass is not None:
        for i,suffix in enumerate(('A','B')):
            fields['mass_'+suffix]=(data.mass[i],np.zeros(3))
    for name,(value,gradient) in fields.items():
        function=name in displacements or np.any(gradient)
        lines += [f'  [{name}]','    family = LAGRANGE',f'    order = {"SECOND" if name in displacements else "FIRST"}']
        if function:lines += ['    [InitialCondition]','      type = FunctionIC',f'      function = {name}_function','    []']
        else:lines += [f'    initial_condition = {value:.17g}']
        lines += ['  []']
    for name in vectors:
        for axis in range(dim):lines += [f'  [{name}_{axis}]','    family = MONOMIAL','    order = CONSTANT','  []']
    lines += ['[]','[Functions]']
    for name,(value,gradient) in fields.items():
        if name not in displacements and not np.any(gradient):continue
        expr=f'{value:.17g}'+''.join(f'+({gradient[i]:.17g})*{axis}' for i,axis in enumerate(components))
        lines += [f'  [{name}_function]','    type = ParsedFunction',f"    expression = '{expr}'",'  []']
    lines += ['[]','[Materials]','  [active]','    type = ADReferenceDamageEnergy',f"    displacements = '{' '.join(displacements)}'",'    damage = damage','    pressure_w = pw','    gas_saturation = sg']
    if data.mass is not None:
        lines += ['    mass_A = mass_A','    mass_B = mass_B']
    for name,values in [('G',data.G),('K',data.K),('K_s',data.Ks),('reference_fraction',data.phi0),
                        ('reference_density',data.rho0),('fluid_bulk',data.fluid_bulk),('toughness',data.Gc),
                        ('length',data.ell),('degradation_shape',data.shape)]:
        lines += [f"    {name} = '"+' '.join(f'{v:.17g}' for v in values)+"'"]
    lines += [f'    capillary_offset = {data.capillary_offset}',f'    capillary_curvature = {data.capillary_curvature}','  []','[]','[AuxKernels]']
    for name,(prop,_) in vectors.items():
        for axis in range(dim):
            lines += [f'  [{name}_{axis}]','    type = ADMaterialRealVectorValueAux',f'    variable = {name}_{axis}',
                      f'    property = {prop}',f'    component = {axis}',"    execute_on = 'INITIAL TIMESTEP_END'",'  []']
    lines += ['[]','[Postprocessors]']
    for key in expected:
        vector=any(key.startswith(name+'_') for name in vectors)
        lines += [f'  [{key}]',f'    type = {"ElementAverageValue" if vector else "ADElementAverageMaterialProperty"}',
                  f'    {"variable" if vector else "mat_prop"} = {key}',"    execute_on = 'INITIAL TIMESTEP_END'",'  []']
    lines += ['[]','[Executioner]','  type = Steady','  [Quadrature]','    order = FIFTH','  []','[]','[Outputs]','  csv = true','[]']
    Path(path).parent.mkdir(parents=True,exist_ok=True);Path(path).write_text('\n'.join(lines)+'\n')
    return expected

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output');args=parser.parse_args();generate(args.output)
