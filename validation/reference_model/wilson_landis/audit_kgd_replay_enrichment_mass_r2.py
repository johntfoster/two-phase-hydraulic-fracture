"""Audit the single-water EG mass rows with symbolic CG trace cancellation.

The actual DG input penalizes pressure_cell alone. The globally continuous
pressure has exactly zero jump; forming two total pressures and subtracting
them can lose small enrichment jumps and amplify ulps through high mobility.
Retain the original audit bytecode, precise volumes and all numerical gates.
Only the facet-only pressure representation used for that jump changes.
"""
from pathlib import Path
import argparse,json,types
import numpy as np
from audit_kgd_replay_precision_r2 import DirectExtendedFields,sha
from verify_circular_control_mass_precision import PrecisionArrays,qualify
from compare_joint_startup_scales import section
import verify_circular_kgd_mass as original


class EnrichmentFields(DirectExtendedFields):
    last=None
    def __init__(self,case):
        super().__init__(case)
        deck=Path(self.receipt['command'][self.receipt['command'].index('-i')+1]).read_text()
        assert '    pressure = eg_pressure_enrichment_w\n' in section(deck,'DGKernels')
        assert ('    property_name = eg_pressure_enrichment_w\n    coupled_variables = pressure_cell\n'
                '    expression = pressure_cell\n') in section(deck,'Materials')
        assert 'gas_saturation' not in section(deck,'Materials')
        self.pending=None;self.roundoff=np.zeros((len(self.times)-1,len(self.conn)),dtype=np.longdouble)
        self.max_jump_error=0.;self.max_flux_error=0.;type(self).last=self
    def state(self,k,elements,xi,eta,material=False,mobility=False,heating=False):
        s=super().state(k,elements,xi,eta,material,mobility,heating)
        if mobility and not material and not heating:
            e=np.atleast_1d(elements);full=s['pressure'].copy();pc=self.cell['pressure_cell'][k,e]
            if self.pending is None:self.pending=(k,e.copy(),s,full,pc.copy(),float(np.asarray(xi).flat[0]),float(np.asarray(eta).flat[0]))
            else:
                old,left,a,pa,ca,x,y=self.pending;assert old==k and len(left)==len(e)
                if y==-1:side,z=0,x
                elif x==1:side,z=1,y
                elif y==1:side,z=2,-x
                else:assert x==-1;side,z=3,-y
                direction=np.array([(1.,0.),(0.,1.),(-1.,0.),(0.,-1.)][side])
                tangent=np.einsum('eij,j->ei',a['reference_jacobian'],direction)
                area_vector=np.stack([tangent[:,1],-tangent[:,0]],axis=-1)
                length=np.linalg.norm(area_vector,axis=-1);normal=area_vector/length[:,None]
                mobility_n=.5*np.einsum('ei,eij,ej->e',normal,a['mobility'][:,:2,:2]+s['mobility'][:,:2,:2],normal)
                penalty=4/np.minimum(self.h[left],self.h[e])*mobility_n
                raw=pa-full;stable=ca-pc
                physical=.5*np.einsum('ei,ei->e',a['W'][:,:2]+s['W'][:,:2],normal)
                raw_rate=physical+penalty*raw;stable_rate=physical+penalty*stable
                nodes,weights=np.polynomial.legendre.leggauss(3);j=int(np.argmin(abs(nodes-z)))
                assert abs(nodes[j]-z)<1e-14;weight=weights[j]
                delta=np.asarray(weight*length*raw_rate,dtype=np.longdouble)-np.asarray(weight*length*stable_rate,dtype=np.longdouble)
                np.add.at(self.roundoff[k-1],left,delta);np.add.at(self.roundoff[k-1],e,-delta)
                self.max_jump_error=max(self.max_jump_error,float(np.max(abs(raw-stable))))
                self.max_flux_error=max(self.max_flux_error,float(np.max(abs(penalty*(raw-stable)))))
                self.pending=None
            # Mobility and physical flux were evaluated with the full pressure above.
            # The caller uses this facet value only to form a pressure jump.
            s['pressure']=pc
        return s


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--damage-gate',required=True);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    damage=E/(a.damage_gate+'.json');gate=json.loads(damage.read_text());assert gate['passed'] and gate['case']==a.case
    for q,h in gate['bindings'].items():assert sha(q)==h,q
    f=EnrichmentFields(a.case);qualification=qualify(f.data)
    context=dict(original.audit.__globals__,Fields=EnrichmentFields,np=PrecisionArrays())
    audit=types.FunctionType(original.audit.__code__,context);assert audit.__code__.co_code==original.audit.__code__.co_code
    result=audit(a.case);f=EnrichmentFields.last;assert f.pending is None
    position=np.unravel_index(np.argmax(abs(f.roundoff)),f.roundoff.shape)
    diag=dict(maximum_total_trace_jump_roundoff=f.max_jump_error,maximum_penalty_flux_roundoff=f.max_flux_error,
        maximum_cell_row_roundoff=float(np.max(abs(f.roundoff))),worst_step=int(position[0]+1),
        worst_time=float(f.times[position[0]+1]),worst_element_index=int(position[1]),
        worst_reference_centroid=np.mean(f.X[position[1]],axis=0).tolist())
    raw_path=E/(a.case+'-original-audits-r2-mass.json')
    if raw_path.exists():
        raw=json.loads(raw_path.read_text());assert raw['case']==a.case
        diag.update(raw_audit_passed=raw['passed'],raw_maximum_cell_mass_rate_defect=raw['maximum_cell_mass_rate_defect'],
            raw_maximum_explained_within_stable_residual=bool(abs(raw['maximum_cell_mass_rate_defect']-diag['maximum_cell_row_roundoff'])<=result['maximum_cell_mass_rate_defect']+1e-28))
    paths=[Path(__file__),E/(a.case+'-selected-initial-state-r1.json'),Path(__file__).with_name('kgd_replay_metadata_r2.py'),E/(a.case+'-independent-field-assessment-r1.json'),Path(original.__file__),Path('validation/reference_model/wilson_landis/audit_kgd_replay_precision_r2.py'),Path('validation/reference_model/wilson_landis/verify_circular_control_mass_precision.py'),damage]
    if raw_path.exists():paths.append(raw_path)
    kernel=Path(f.p['app']).resolve().parent/'src/dgkernels/ADEGPhaseMassFlux.C';assert '_pressure[_qp]-_neighbor_pressure[_qp]' in kernel.read_text();paths.append(kernel)
    result.update(scope=__doc__, initialization='fresh_Exodus_loaded_state_transfer', actual_native_restart_used=False,scalar_precision_qualification=qualification,original_mass_audit_bytecode_unchanged=True,
        audit_bytecode_unchanged=True,direct_completed_metadata=True,continuous_pressure_cancelled_symbolically_on_facets=True,
        source_DG_property='eg_pressure_enrichment_w = pressure_cell',face_roundoff_diagnostic=diag,
        maximum_extended_mineral_root_residual=EnrichmentFields.maximum_root_residual,
        physical_equations_fields_and_acceptance_tolerances_unchanged=True,full_figure_agreement_established=False)
    result['bindings'].update({str(p):sha(p) for p in paths});out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,result['passed'],result['comparison_normalized_defects'],diag,flush=True);assert result['passed']
if __name__=='__main__':main()
