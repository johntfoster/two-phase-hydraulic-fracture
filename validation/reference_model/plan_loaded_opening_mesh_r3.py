"""Plan nested normal refinement from a loaded state's measured current map.

Restrict the exact parent Q2 deformation to candidate-opening rows and verify
actual full current chords before writing meshes. The subdivision search
forecasts from measured counts and caches repeated geometry evaluations. Preserve tangential edges
and all source-support faces. Predictions at a frozen parent state do not
verify the re-equilibrated solution, physical sides or propagation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset
from diagnose_static_mesh_transfer import read
from transverse_mesh import rectangular_layout
from nested_opening_mesh import restricted_cells, write_grid
from conditioned_opening_geometry import mesh_section


_prediction_cache = {}


def predict(sections, factor):
    key = (tuple(id(s) for s in sections), factor)
    if key not in _prediction_cache:
        _prediction_cache[key] = [mesh_section(restricted_cells(s['cells'],factor),
            s['origin'],[0.,1.],s['interval']) for s in sections]
    return _prediction_cache[key]


def choose_factor(sections, target, maximum=16384):
    """Forecast a subdivision, then require the actual chord-count condition."""
    factor = 1
    while True:
        count = min(r['effective_current_elements'] for r in predict(sections,factor))
        if count >= target:
            return factor
        if factor == maximum:
            raise ValueError('Required subdivision exceeds explicit planning limit.')
        forecast = 2*factor if count <= 0 else int(np.ceil(factor*target/count))+1
        factor = min(maximum,max(factor+1,forecast))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case');p.add_argument('--opening',required=True)
    p.add_argument('--gates',nargs='+',required=True)
    p.add_argument('--stations',nargs='+',type=float,required=True)
    p.add_argument('--geometry-qualification',default='conditioned-current-opening-map-inverse-r1')
    p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json')
    root=Path('build/reference-model')/a.name;assert not out.exists() and not root.exists()
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    runpath=E/(a.case+'.json');run=json.loads(runpath.read_text())
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    params=run['parameters'];assert params['stage']=='coupled_loading'
    assert params['grain_compliance_choice']=='physical'
    assert params['beta_s']==1/params['material']['K_s']
    openingpath=E/(a.opening+'.json');opening=json.loads(openingpath.read_text())
    assert opening['case']==a.case
    qualification=E/(a.geometry_qualification+'.json')
    qualified=json.loads(qualification.read_text());assert qualified['passed']
    paths=[runpath,openingpath,qualification]
    for gate in a.gates:
        path=E/(gate+'.json');r=json.loads(path.read_text());assert r['passed'] and r['case']==a.case
        paths.append(path)
    for path in paths:
        for source,digest in json.loads(path.read_text()).get('bindings',{}).items():
            assert sha(source)==digest,source
    field=Path('build/reference-model')/(a.case+'.e');assert sha(field)==run['bindings'][str(field)]
    with Dataset(field) as f:time=float(f['time_whole'][-1])
    X,u=read(field,-1);layout=rectangular_layout(X);current=X+u;sections=[];row_ids=set()
    for station in a.stations:
        candidates=[r for r in opening['records'] if r['reference_station']==station and r['time']==time]
        assert len(candidates)==1,'Opening record must match the saved terminal state exactly.'
        row=candidates[0];g=row['candidate_opening_current_geometry']
        ids=sorted({c['cell'] for c in g['chords']});assert ids
        # This planner supports the documented straight horizontal sections.
        assert np.max(abs(row['primary_candidate']['current_normal']-np.array([0.,1.])))<1e-12
        for e in ids:row_ids.add(int(np.searchsorted(layout['y_edges'],X[e,0,1])))
        sections.append(dict(reference_station=station,cells=current[ids],origin=row['current_section_origin'],
                             interval=g['opening_interval'],parent_geometry=g))
    factor=choose_factor(sections,8.)
    finer=2*factor
    while min(r['effective_current_elements'] for r in predict(sections,finer))<16.:finer+=factor
    root.mkdir();records=[]
    for target,count in [(8,factor),(16,finer)]:
        y=[layout['y_edges'][0]]
        for j,(lo,hi) in enumerate(zip(layout['y_edges'][:-1],layout['y_edges'][1:])):
            y.extend(np.linspace(lo,hi,count+1 if j in row_ids else 2)[1:])
        y=np.asarray(y);assert np.all(np.isin(layout['y_edges'],y))
        mesh=root/f'target{target}.msh';elements=write_grid(mesh,layout['x_edges'],y);paths.append(mesh)
        geometry=predict(sections,count);assert min(r['effective_current_elements'] for r in geometry)>=target
        records.append(dict(target_current_elements=target,parent_normal_subdivision=count,
            reference_refined_rows=sorted(row_ids),elements=elements,mesh=str(mesh),
            mesh_sha256=sha(mesh),predictions=[dict(reference_station=s['reference_station'],geometry=g)
                                              for s,g in zip(sections,geometry)]))
    paths.extend([field,Path(__file__),Path(__file__).with_name('conditioned_opening_geometry.py'),Path(__file__).with_name('nested_opening_mesh.py'),
                  Path(__file__).with_name('transverse_mesh.py'),Path(__file__).with_name('diagnose_static_mesh_transfer.py'),
                  Path(__file__).parent/'wilson_landis/opening_geometry.py',Path(__file__).parent/'wilson_landis/circular_mesh.py'])
    result=dict(scope=__doc__,case=a.case,time=time,records=records,
        physical_side_identification_accepted=False,physical_opening_resolution_verified=False,
        prediction_is_not_re_equilibrated_or_coupled_evidence=True,normal_refinement_only=True,
        subdivision_selection='forecast then exact full-chord verification; cached repeated evaluations',
        minimum_subdivision_claimed=False,
        source_edges_and_tangential_spacing_preserved=True,item9_complete=False,
        bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,[(r['elements'],r['parent_normal_subdivision'],[p['geometry']['effective_current_elements'] for p in r['predictions']]) for r in records])


if __name__=='__main__':main()
