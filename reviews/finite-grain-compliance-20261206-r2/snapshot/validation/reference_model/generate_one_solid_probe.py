"""One-solid MOOSE probe with an independently reduced scalar reference."""
from pathlib import Path
import re
import numpy as np
from model import Data
from generate_material_probe import generate


def reference_data():
    # The independent reference retains its historical storage layout with
    # the second solid identically absent. The app accepts no second solid.
    return Data(G=np.array([3.,0.]),K=np.array([8.,0.]),Ks=np.array([8/.3,1.]),
                phi0=np.array([.8,0.]),rho0=np.array([2.,1.,.8,1.2]),
                Gc=np.array([.04,0.]),ell=np.array([.6,1.]),shape=np.array([1.01,1.01]))


def one_solid_probe(path, **options):
    data=options.pop('data',None) or reference_data()
    assert data.mass is None and data.phi0[1]==0
    expected=generate(path,data=data,**options)
    text=Path(path).read_text()
    for stem in ['fracture_solid_fraction','fracture_mineral_volume']:
        old=stem+'_A';expected[stem]=expected.pop(old)
        text=text.replace(old,stem)
        dead=stem+'_B';expected.pop(dead)
        text=re.sub(r'  \['+dead+r'\]\n.*?  \[\]\n','',text,flags=re.S)
    expected['fracture_solid_reference_mass']=float(data.phi0[0]*data.rho0[0])
    text=text.replace('[Postprocessors]\n','[Postprocessors]\n  [fracture_solid_reference_mass]\n    type = ADElementAverageMaterialProperty\n    mat_prop = fracture_solid_reference_mass\n    execute_on = INITIAL\n  []\n')
    fields={'G':data.G[:1],'K':data.K[:1],'K_s':data.Ks[:1],
            'reference_fraction':data.phi0[:1],'reference_density':data.rho0[[0,2,3]],
            'toughness':data.Gc[:1],'length':data.ell[:1],'degradation_shape':data.shape[:1]}
    for key,values in fields.items():
        text,n=re.subn(r'^    '+key+r' = .*$',"    "+key+" = '"+' '.join(f'{v:.17g}' for v in values)+"'",text,flags=re.M)
        assert n==1,key
    Path(path).write_text(text)
    return expected
