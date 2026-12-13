"""Opening and spacing on measured normals of a deformed reference centerline.

Use immutable, domain-checked accepted fields. The reference centerline must
be horizontal on a rectangular mesh; its current image may rotate or curve.
Separate fit candidates, strain localization and damage-band widths. This
reader establishes neither physical sides nor propagating-flow resolution.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring

from accepted_history_snapshot import require_closed_history_data
from deformed_normal_opening import OpeningField,sampling_plan


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case');p.add_argument('--name',required=True)
    p.add_argument('--domain-gate',required=True);p.add_argument('--tip-locations',required=True)
    p.add_argument('--tip-threshold',type=float,default=.5)
    p.add_argument('--center-y',type=float,default=3.);p.add_argument('--state',type=int,default=-1)
    p.add_argument('--straight-reference-centerline',action='store_true',required=True)
    a=p.parse_args();E=Path('validation/evidence/reference-model')
    out=E/(a.name+'.json');assert not out.exists()
    run_path=E/(a.case+'.json');run=json.loads(run_path.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    params=run['parameters'];assert params['material_interface']=='one_solid_s_g_w' and not params['matched']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    domain_path=E/(a.domain_gate+'.json');domain=json.loads(domain_path.read_text())
    assert domain['passed'] and domain['case']==a.case
    controls=[E/(v+'.json') for v in ['deformed-normal-opening-controls-r4',
        'conditioned-current-opening-map-inverse-r1','centered-reference-opening-map-controls-r1']]
    for path in [run_path,domain_path,*controls]:
        record=json.loads(path.read_text())
        if path in controls:assert record['passed']
        for q,digest in record['bindings'].items():assert sha(q)==digest,q
    exodus=Path('build/reference-model')/(a.case+'.e');before=sha(exodus)
    assert run['bindings'][str(exodus)]==before
    with Dataset(exodus) as f:
        assert f['connect1'].elem_type=='QUAD9'
        conn=np.asarray(f['connect1'][:],int)-1
        reference=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])[conn]
        times=np.asarray(f['time_whole'][:]);k=a.state if a.state>=0 else len(times)+a.state
        assert 0<=k<len(times)
        names=list(chartostring(f['name_nod_var'][:]))
        nod={v:np.asarray(f[f'vals_nod_var{names.index(v)+1}'][k])[conn] for v in ['ux','uy','d']}
    field=OpeningField(reference,np.stack([nod['ux'],nod['uy']],axis=-1),nod['d'])
    assert np.min(abs(field.layout['y_edges']-a.center_y))<1e-12
    tip_path=E/(a.tip_locations+'.json');tip=json.loads(tip_path.read_text())
    assert tip['case']==a.case and tip['bindings'][str(exodus)]==before
    for q,digest in tip['bindings'].items():assert sha(q)==digest,q
    saved=[r for r in tip['records'] if r['time']==float(times[k])];assert len(saved)==1
    threshold=[r for r in saved[0]['thresholds'] if r['threshold']==a.tip_threshold];assert len(threshold)==1
    tip_record=threshold[0]
    assert tip_record.get('component_normal_ridge_passed',saved[0]['sampled_normal_ridge_passed'])
    plan=sampling_plan(params['material']['length']);records=[];unavailable=[]
    for station in tip_record['stations']:
        if not station['available']:
            unavailable.append(station);continue
        row=field.measure(station['reference_x'],a.center_y,plan)
        assert np.linalg.norm(np.array(row['current_normal'])-station['current_normal'])<1e-9
        row.update(time=float(times[k]),own_tip_distance=station)
        records.append(row)
        print(row['reference_station'],row['current_normal'],row.get('candidate_opening_range'),flush=True)
    assert sha(exodus)==before
    paths=[Path(__file__),Path('validation/reference_model/deformed_normal_opening.py'),
        Path('validation/reference_model/conditioned_opening_geometry.py'),run_path,exodus,domain_path,tip_path,*controls]
    out.write_text(json.dumps(dict(scope=__doc__,case=a.case,records=records,
        straight_reference_centerline_explicit=True,current_normal_from_actual_Q2_map=True,
        horizontal_current_symmetry_assumed=False,sampling_plan=plan,
        own_tip_threshold=a.tip_threshold,unavailable_own_tip_sections=unavailable,
        accepted_history_snapshot=run.get('accepted_history_snapshot',False),
        full_physics_acceptance_verified=False,physical_sides_accepted=False,
        physical_viscosity_opening_range_established=False,opening_resolution_item9='outstanding',
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,flush=True)


if __name__=='__main__':main()
