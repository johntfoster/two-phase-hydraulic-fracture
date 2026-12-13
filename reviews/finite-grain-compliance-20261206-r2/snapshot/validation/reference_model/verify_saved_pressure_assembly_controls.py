"""Affine Piola and discontinuous-fraction controls for pressure assembly.

An analytic piecewise-affine fraction and constant finite deformation give
zero force on every free continuous quadratic test. Omitting fraction facets
must fail that identity. No stored physical state or equation is changed.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from diagnose_saved_constant_pressure import Reconstruction
from transverse_mesh import reference_shapes


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
    p.add_argument('--case',default='physical-water-prepared-coarse-tight-r3');a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    r=Reconstruction(a.case);F=np.array([[1.1,.13,0.],[.02,.93,0.],[0.,0.,1.]])
    J=np.linalg.det(F);inverse=np.linalg.inv(F)
    def prescribed(ids,xi,eta):
        ids=np.asarray(ids);basis=[reference_shapes(r.X[e],xi,eta) for e in ids]
        N=basis[0][0];G=np.array([s[1] for s in basis]);x=np.einsum('n,eni->ei',N,r.X[ids])
        phi=.2+.03*x[:,0]+.02*x[:,1]+.001*ids
        gradient=np.array([.03,.02])@inverse[:2,:2]
        return dict(N=N,G=G,F=np.broadcast_to(F,(len(ids),3,3)),J=np.full(len(ids),J),
            inverse=np.broadcast_to(inverse,(len(ids),3,3)),phi=phi,gradphi=np.broadcast_to(gradient,(len(ids),2)))
    r.point=prescribed
    records=[r.assemble(order) for order in [3,4,5]]
    grid=r.layout['grid'];r.layout['grid']={}
    omitted=r.assemble(3);r.layout['grid']=grid
    maximum=max(row['maximum_free_velocity_row_pressure_force_per_unit_pressure'] for row in records)
    assert maximum<2e-14,maximum
    assert omitted['maximum_free_velocity_row_pressure_force_per_unit_pressure']>1e-5
    paths=[Path(__file__),Path(__file__).with_name('diagnose_saved_constant_pressure.py'),
        Path(__file__).with_name('transverse_mesh.py'),r.receipt,r.field]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,maximum_free_pressure_force=maximum,
        omitted_fraction_facet_negative_control=omitted,records=records,
        source_state_used_only_as_reference_mesh=True,physical_flow_or_propagation_verified=False,
        bindings={str(path.resolve()):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(out,maximum,omitted['maximum_free_velocity_row_pressure_force_per_unit_pressure'])


if __name__=='__main__':main()
