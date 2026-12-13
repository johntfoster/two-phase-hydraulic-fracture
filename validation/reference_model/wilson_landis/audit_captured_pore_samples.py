"""Sample raw pore fractions in frozen accepted states from an observed live run.

Reuse the circular field reconstruction at the original volume, face and
corner points. Selected-state samples do not certify every polynomial point,
a completed history, conservation, work or KGD agreement.
"""
from pathlib import Path
import argparse
import json

import numpy as np
from circular_kgd_fields import Fields, Data, edge_point
from capture_wl_diagnostic_states import sha


class CapturedFields(Fields):
    """Supply immutable packet fields to the original point reconstruction."""
    def __init__(self, capture):
        self.p = p = capture['parameters']
        assert p['material_interface'] == 'one_solid_s_g_w' and p['water_bulk'] == 0 and p['beta_s'] == 0
        packet = np.load(capture['packet'])
        self.conn = packet['connectivity']; self.points = packet['points']; self.X = self.points[self.conn]
        self.times = packet['times']; self.source_indices = packet['selected_indices']
        self.nodal = {n:packet['nodal_'+n] for n in ['ux','uy','qx','qy','d','pw']}
        self.cell = {n:packet['cell_'+n] for n in ['pressure_cell','water_mass_cell','cell_h']}
        self.u = np.stack([self.nodal[n][:,self.conn] for n in ['ux','uy']],axis=-1)
        self.q = np.stack([self.nodal[n][:,self.conn] for n in ['qx','qy']],axis=-1)
        self.data = Data(G=np.array([p['G'],0.]),K=np.array([p['K'],0.]),Ks=np.array([p['K_s'],1.]),
            phi0=np.array([p['reference_solid_fraction'],0.]),rho0=np.ones(4),fluid_bulk=np.zeros(2),
            Gc=np.array([p['Gc']/p['reference_solid_fraction'],0.]),ell=np.full(2,p['ell_s']),
            shape=np.full(2,1.01),capillary_offset=0.,capillary_curvature=0.)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture');parser.add_argument('--name',required=True);a=parser.parse_args()
    E = Path('validation/evidence/reference-model');source=E/(a.capture+'.json');target=E/(a.name+'.json')
    assert not target.exists();capture=json.loads(source.read_text())
    assert capture['passed'] and capture['source_running_at_capture'] and not capture['source_execution_complete']
    for p,h in capture['bindings'].items():assert sha(p)==h,p
    f=CapturedFields(capture);elements=np.arange(len(f.conn));q=np.polynomial.legendre.leggauss(3)[0]
    points=[('volume',x,y) for x in q for y in q]
    points += [('face',*edge_point(side,z)) for side in range(4) for z in q]
    points += [('corner',x,y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    records=[];eps=32*np.finfo(float).eps
    for k,t in enumerate(f.times):
        minimum=dict(volume=1.,face=1.,corner=1.);minJ=np.inf;minD=1.;maxD=0.
        for kind,x,y in points:
            state=f.state(k,elements,x,y,material=True)
            minimum[kind]=min(minimum[kind],float(state['pore_fraction'].min()))
            minJ=min(minJ,float(state['J'].min()));minD=min(minD,float(state['d'].min()));maxD=max(maxD,float(state['d'].max()))
        records.append(dict(source_state=int(f.source_indices[k]),time=float(t),minimum_pore_fraction=minimum,
            minimum_J=minJ,raw_damage_range=[minD,maxD],passed=bool(min(minimum.values())>0 and minJ>0 and minD>=-eps and maxD<=1+eps)))
    result=dict(scope=__doc__,source_case=capture['source_case'],capture=str(source),passed=all(r['passed'] for r in records),
        selected_saved_state_records=records,points_per_element_per_state=len(points),raw_fields_used_without_clipping=True,
        global_polynomial_positivity_certificate=False,completed_execution_qualified=False,complete_history_qualified=False,KGD_agreement_verified=False,
        bindings={str(p):sha(p) for p in [Path(__file__),source,Path(capture['packet']),Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('batched_pressure_potential.py')]})
    target.write_text(json.dumps(result,indent=2)+'\n');print(target,result['passed'],records[-1]['minimum_pore_fraction'],flush=True)
    assert result['passed'],'Preserve a failed sampled-pore diagnostic; do not clip the fields.'


if __name__ == '__main__':main()
