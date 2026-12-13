"""Explicit units and prescribed data for the active one-solid fracture law.

These are illustrative inputs, not calibrated material data. Conversions use
reference volume and mass; two-dimensional injection is per unit thickness.
No constitutive equation or stabilization choice is changed here.
"""
from dataclasses import asdict,dataclass,replace
from pathlib import Path
import numpy as np
from input_file import block,section
from model import Data


@dataclass(frozen=True)
class Scales:
    length: float = .001
    pressure: float = 1.2e9
    time: float = .01
    density: float = 1000.

    def __post_init__(self):
        if not all(np.isfinite(v) and v>0 for v in asdict(self).values()):
            raise ValueError('Unit scales must be finite and positive.')

    @property
    def velocity(self):return self.length/self.time

    @property
    def mass_rate_per_thickness(self):return self.density*self.length**2/self.time


@dataclass(frozen=True)
class CaseData:
    G: float = 1.2e9
    K: float = 3.e9
    K_s: float = 3.e10
    solid_fraction: float = .8
    densities: tuple = (2600.,1.2,1000.)
    gas_bulk: float = 1.e5
    water_bulk: float = 2.2e9
    gas_viscosity: float = 1.8e-5
    water_viscosity: float = .001
    permeability: float = 1.e-14
    toughness: float = 10.
    length: float = .0001
    damage_viscosity: float = 1.
    degradation_shape: float = 1.01
    capillary_offset: float = 0.
    capillary_curvature: float = 0.

    def __post_init__(self):
        positive=['G','K','K_s','gas_bulk','water_bulk','gas_viscosity',
                  'water_viscosity','permeability','toughness','length','damage_viscosity']
        if not all(np.isfinite(getattr(self,k)) and getattr(self,k)>0 for k in positive):
            raise ValueError('Material scales must be finite and positive.')
        if not (0<self.solid_fraction<1 and 2*self.G/3<=self.K<self.solid_fraction*self.K_s):
            raise ValueError('Require admissible reference solid fraction and moduli.')
        if len(self.densities)!=3 or not all(np.isfinite(r) and r>0 for r in self.densities):
            raise ValueError('Require solid, gas and water intrinsic reference densities.')
        if not (np.isfinite(self.degradation_shape) and self.degradation_shape>1 and
                np.isfinite(self.capillary_offset) and np.isfinite(self.capillary_curvature) and self.capillary_curvature>=0):
            raise ValueError('Invalid degradation or capillary data.')

    def nondimensional(self,scales):
        p,l,t,r=scales.pressure,scales.length,scales.time,scales.density
        return replace(self,G=self.G/p,K=self.K/p,K_s=self.K_s/p,
            densities=tuple(v/r for v in self.densities),gas_bulk=self.gas_bulk/p,
            water_bulk=self.water_bulk/p,gas_viscosity=self.gas_viscosity/(p*t),
            water_viscosity=self.water_viscosity/(p*t),permeability=self.permeability/l**2,
            toughness=self.toughness/(p*l),length=self.length/l,
            damage_viscosity=self.damage_viscosity/(p*t),
            capillary_offset=self.capillary_offset/p,capillary_curvature=self.capillary_curvature/p)

    def reference_data(self):
        # The independent scalar reference retains a zero-mass second-solid slot.
        return Data(G=np.array([self.G,0.]),K=np.array([self.K,0.]),
            Ks=np.array([self.K_s,1.]),phi0=np.array([self.solid_fraction,0.]),
            rho0=np.array([self.densities[0],1.,*self.densities[1:]]),
            fluid_bulk=np.array([self.gas_bulk,self.water_bulk]),
            Gc=np.array([self.toughness,0.]),ell=np.array([self.length,1.]),
            shape=np.array([self.degradation_shape,1.01]),
            capillary_offset=self.capillary_offset,capillary_curvature=self.capillary_curvature)


def generate_case(path,case=None,components=None,**kwargs):
    """Reuse the active EG factory, with explicit data replacing its old defaults.

    With no case, both deck bytes and return data retain the original behavior.
    Coordinates and time arguments are in the same units as the supplied case.
    """
    from fracture_injection import generate
    if case is None:return generate(path,components=components,**kwargs)
    for key in ['gas_viscosity','water_viscosity','water_bulk','capillary_curvature']:
        if key in kwargs:raise ValueError('Supply '+key+' through CaseData only.')
    if kwargs.get('matched',False):raise ValueError('Physical intrinsic cases do not select the matched apparent-viscosity benchmark.')
    parts={}
    generate(path,components=parts,gas_viscosity=case.gas_viscosity,
             water_viscosity=case.water_viscosity,water_bulk=case.water_bulk,
             capillary_curvature=case.capillary_curvature,**kwargs)
    active=parts['Materials']['active'];active.update(G=case.G,K=case.K,K_s=case.K_s,
        reference_fraction=case.solid_fraction,reference_density="'"+' '.join(map(str,case.densities))+"'",
        fluid_bulk=f"'{case.gas_bulk} {case.water_bulk}'",toughness=case.toughness,
        length=case.length,degradation_shape=case.degradation_shape,capillary_offset=case.capillary_offset)
    parts['Functions']['starter']['expression']=f"'exp(-sqrt(max(abs(x-3)-1,0)^2+(y-3)^2)/{case.length})'"
    if 'damage' in parts['Kernels']:parts['Kernels']['damage']['rate_coefficient']=case.damage_viscosity
    for name,value in parts['Materials'].items():
        if name.startswith(('flow_','eg_transport_')):value['permeability']=case.permeability
    original=Path(path).read_text();start=original.find('[Mesh]\n')
    markers=[original.find(m,start) for m in ['[Dampers]\n','[Executioner]\n']]
    tail=min(i for i in markers if i>=0)
    Path(path).write_text(original[:start]+''.join(section(title,[block(k,v) for k,v in entries.items()])
        for title,entries in parts.items() if entries)+original[tail:])
    if components is not None:components.update(parts)
    return dict(G=case.G,K=case.K,K_s=case.K_s,reference_solid_fraction=case.solid_fraction,
        reference_density=list(case.densities),toughness=case.toughness,length=case.length,
        degradation_shape=case.degradation_shape,gas_viscosity=case.gas_viscosity,
        water_viscosity=case.water_viscosity,permeability=case.permeability,
        gas_bulk=case.gas_bulk,water_bulk=case.water_bulk,damage_viscosity=case.damage_viscosity,
        capillary_offset=case.capillary_offset,capillary_curvature=case.capillary_curvature)
