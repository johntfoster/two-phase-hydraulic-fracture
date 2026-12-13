"""Identify the unspecified Figure2 cutoff from its closed profile only.

Use the independently qualified strip operator. Keep permeability, mesh,
opening and damage fixed; predict the open profile without fitting it.
This is parameter reconstruction from a published curve, not a constitutive
validation or a fully specified source reproduction.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.optimize import minimize_scalar
from verify_explicit_grain_fixed_strip import reference


def profile(row,coordinate):
    solution=reference(row);h=row['h'];a=row['opening'];J=1+a/h
    x=np.where(coordinate<-(h+a)/2,100+coordinate+a/2,
               np.where(coordinate>(h+a)/2,100+coordinate-a/2,100+coordinate/J))
    edges=solution['edges'];e=np.clip(np.searchsorted(edges,x,side='right')-1,0,len(edges)-2)
    z=2*(x-edges[e])/(edges[e+1]-edges[e])-1
    N=np.column_stack([z*(z-1)/2,z*(z+1)/2,1-z*z]);ids=np.column_stack([2*e,2*e+2,2*e+1])
    return np.sum(N*solution['q'][ids],axis=1)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    gate=E/'explicit-grain-WL-fixed-strip-independent-operator-r1.json';control=json.loads(gate.read_text());assert control['passed']
    for source,digest in control['bindings'].items():assert sha(source)==digest,source
    data=Path('references/data/wilson-landis-published-curves');paths=[Path(__file__),Path(__file__).with_name('verify_explicit_grain_fixed_strip.py'),gate]
    points={}
    for kind in ['closed','open']:
        path=data/f'fig2-{kind}-flux.csv';paths.append(path);points[kind]=np.genfromtxt(path,delimiter=',',names=True)
    base=dict(h=.25,opening=.01,scaled=True,permeability=.001,critical_stretch=1.002)
    closed=points['closed'];scale=float(np.max(abs(closed['value'])))
    def objective(log_delta):
        row=dict(base,critical_stretch=1+10**log_delta)
        return float(np.mean(((profile(row,closed['x'])-closed['value'])/scale)**2))
    fit=minimize_scalar(objective,bounds=(-4.,0.),method='bounded',options={'xatol':1e-10})
    assert fit.success;cutoff=1+10**float(fit.x);records=[]
    for kind,opening in [('closed',.01),('open',2.)]:
        source=points[kind];q=profile(dict(base,opening=opening,critical_stretch=cutoff),source['x']);error=q-source['value']
        records.append(dict(panel=kind,used_for_identification=kind=='closed',opening=opening,
            peak_normalized_maximum_error=float(np.max(abs(error))/np.max(abs(source['value']))),
            RMS_peak_normalized_error=float(np.sqrt(np.mean(error**2))/np.max(abs(source['value']))),
            points_within_digitized_half_stroke=int(np.sum(abs(error)<=source['half_stroke_width'])),points=len(source)))
    sensitivity=[]
    for c in [1.002,1.01,1.02,1.05,1.1,1.2,1.5,2.]:
        sensitivity.append(dict(cutoff=c,closed_peak=float(np.max(profile(dict(base,critical_stretch=c),closed['x']))),closed_objective=objective(np.log10(c-1))))
    result=dict(scope=__doc__,optimizer_success=bool(fit.success),identified_cutoff=cutoff,
                implied_sqrt_Gc_over_Eell=(cutoff-1)/2,identification_range=[1.0001,2.],
                fixed_parameters=base,records=records,sensitivity=sensitivity,
                fitted_to_closed_only=True,open_profile_is_holdout=True,
                fully_specified_source_reproduction=False,coupled_fracture_validation=False,
                bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,cutoff,records,flush=True)


if __name__=='__main__':main()
