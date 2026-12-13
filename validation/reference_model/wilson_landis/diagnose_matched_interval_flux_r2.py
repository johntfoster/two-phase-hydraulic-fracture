"""Compare backward-Euler fluxes accumulated over identical accepted intervals.

Each saved flux belongs to its preceding accepted time interval. Fine fluxes
are accumulated with their actual durations; no state or flux is interpolated.
This diagnostic retains the separate failed endpoint-flux accuracy gate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from circular_kgd_fields import Fields, basis

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--comparison',required=True);p.add_argument('--name',required=True)
    a=p.parse_args();E=Path('validation/evidence/reference-model')
    comparison=E/(a.comparison+'.json');r=json.loads(comparison.read_text())
    for path,digest in r['bindings'].items():assert sha(path)==digest,path
    c,f=[Fields(r[k]) for k in ['coarse_case','fine_case']]
    np.testing.assert_array_equal(c.conn,f.conn);np.testing.assert_array_equal(c.points,f.points)
    # Resolve the trajectory metadata for either zero-advance closure.
    # The closure itself adds no intervals; retain its original producer.
    sources=[];parameters=[]
    for g in [c,f]:
        source=g.receipt.get('original_trajectory_receipt')
        if source:
            sources.append(Path(source))
            original=json.loads(Path(source).read_text())['parameters']
            parameters.append(g.receipt.get('closed_trajectory_parameters',original))
        else:parameters.append(g.p)
    initial=parameters[0]['native_recovery_inherited_frames']-1
    assert initial==parameters[1]['native_recovery_inherited_frames']-1
    np.testing.assert_array_equal(c.times[:initial+1],f.times[:initial+1])
    gauss,weights=np.polynomial.legendre.leggauss(3)
    def norm_difference(left,right):
        error=0.;norm=0.;maximum=0.
        for x,wx in zip(gauss,weights):
            for y,wy in zip(gauss,weights):
                N,G,_,_=basis(x,y);N=N[0];G=G[0]
                dv=wx*wy*np.linalg.det(np.einsum('eni,nj->eij',c.X,G))
                values=[np.einsum('n,eni->ei',N,v) for v in [left,right]]
                delta=values[0]-values[1]
                error+=float(dv@np.sum(delta**2,axis=1));norm+=float(dv@np.sum(values[1]**2,axis=1))
                maximum=max(maximum,float(np.max(abs(delta))))
        return dict(relative_reference_volume_L2_difference=None if norm==0 else float(np.sqrt(error/norm)),
                    absolute_reference_volume_L2_difference=float(np.sqrt(error)),
                    fine_reference_volume_L2_norm=float(np.sqrt(norm)),maximum_absolute_difference=maximum)
    records=[];total_left=np.zeros_like(c.q[-1]);total_right=np.zeros_like(f.q[-1])
    for k in range(initial+1,len(c.times)):
        begin,end=c.times[k-1:k+1];dt=end-begin
        edges=[]
        for t in [begin,end]:
            matches=np.flatnonzero(abs(f.times-t)<1e-10);assert len(matches)==1;edges.append(int(matches[0]))
        first,last=edges;assert last>first
        increments=np.diff(f.times[first:last+1]);np.testing.assert_allclose(increments.sum(),dt,rtol=1e-13,atol=1e-10)
        fine_integral=np.einsum('t,teni->eni',increments,f.q[first+1:last+1])
        coarse_integral=dt*c.q[k]
        total_left+=coarse_integral;total_right+=fine_integral
        records.append(dict(coarse_accepted_state=k,fine_accepted_states=list(range(first+1,last+1)),
            interval=[float(begin),float(end)],comparison_time_interval=[float(begin/c.p['time_scale']),float(end/c.p['time_scale'])],
            duration_weighted_flux=norm_difference(coarse_integral/dt,fine_integral/dt)))
    result=dict(scope=__doc__,diagnostic_completed=True,coarse_case=r['coarse_case'],fine_case=r['fine_case'],
        original_endpoint_comparison_passed=r['passed'],
        original_endpoint_flux_relative_difference=r['metrics']['relative_volume_flux']['relative_L2_difference'],
        original_endpoint_flux_gate_unchanged=True,intervals=records,
        full_window_integrated_relative_volume_flux=norm_difference(total_left,total_right),
        temporal_accuracy_or_KGD_agreement_established=False,
        saved_states_interpolated=False,bindings={str(p):sha(p) for p in [Path(__file__),comparison,c.receipt_path,f.receipt_path,c.exodus,f.exodus,Path(__file__).with_name('circular_kgd_fields.py'),*sources]})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)

if __name__=='__main__':main()
