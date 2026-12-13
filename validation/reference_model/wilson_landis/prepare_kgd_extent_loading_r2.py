"""Prepare a KGD mesh-extent control from its own audited equilibrium.

Retain every physical and numerical input except mesh, prepared fields and
the prepared modal amplitudes. The short coupled run needs its own six audits.
"""
from pathlib import Path
import argparse,hashlib,json,re
from netCDF4 import Dataset,chartostring
from kgd_actual_mesh_metadata import measured_metadata, dependencies

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checked(path):
    r=json.loads(path.read_text())
    for p,h in r['bindings'].items():assert sha(p)==h,p
    return r

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True);parser.add_argument('--preparation',required=True)
    parser.add_argument('--equilibrium',required=True);parser.add_argument('--admissibility',required=True)
    parser.add_argument('--name',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');run=checked(source)
    prep_path=E/(a.preparation+'.json');prep=checked(prep_path)
    assert run['exit_code']==prep['exit_code']==0 and run['all_ranks_library_verified'] and prep['all_ranks_library_verified']
    assert run['library_sha256']==prep['library_sha256']
    gates=[]
    for name in [a.equilibrium,a.admissibility]:
        path=E/(name+'.json');r=checked(path)
        assert r['passed'] and r['case']==a.preparation
        assert r['bindings'][str(prep_path)]==sha(prep_path)
        gates.append(path)
    equilibrium=checked(gates[0]);domain=checked(gates[1])
    assert equilibrium['gates']==dict(normalized_displacement_and_modal=1e-10,
        damage_KKT_divided_by_Gc=1e-4,relative_energy=1e-10)
    assert domain['records'] and all(row['passed'] for row in domain['records'])
    p=dict(run['parameters']);q=prep['parameters'];assert p['stage']=='coupled_loading' and q['stage']=='mechanical_preparation'
    for key in ['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','initial_half_length','radius','modes','opening_scale']:
        assert p[key]==q[key],key
    assert p['spacing']==q['spacing'], 'Extent controls retain the local crack spacing.'
    assert p['nl_abs_tol']==1e-12 and p['water_bulk']==p['beta_s']==0
    original=Path(run['command'][run['command'].index('-i')+1]);old=original.read_text()
    mesh_old=str(Path(p['reference_mesh_runtime_path']).resolve());mesh_new=str(Path(q['reference_mesh_runtime_path']).resolve())
    field_old=str((Path('build/reference-model/wilson-landis')/(p['prepared_case']+'.e')).resolve())
    field=Path('build/reference-model/wilson-landis')/(a.preparation+'.e');field_new=str(field.resolve())
    assert old.count(mesh_old)==old.count(field_old)==1
    with Dataset(field) as f:
        names=list(chartostring(f['name_glo_var'][:]))
        values=f['vals_glo_var'][-1]
        modes=[float(values[names.index('modal_'+str(i))]) for i in range(2*q['modes']+1)]
    block=re.search(r'^  \[amplitudes\]\n    type = ScalarComponentIC\n.*?^  \[\]',old,re.M|re.S);assert block
    value=re.search(r"^    values = '([^']+)'$",block[0],re.M);assert value
    before=value[1];after=' '.join(repr(v) for v in modes)
    text=old.replace(mesh_old,mesh_new).replace(field_old,field_new).replace("values = '"+before+"'","values = '"+after+"'")
    assert text.replace(mesh_new,mesh_old).replace(field_new,field_old).replace("values = '"+after+"'","values = '"+before+"'")==old
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;runtime.mkdir(exist_ok=False);deck=runtime/'flow.i';deck.write_text(text)
    p.update(name=a.name,core_half_width=q['core_half_width'],core_height=q['core_height'],spacing=q['spacing'],core_x_edges=q['core_x_edges'],core_y_edges=q['core_y_edges'],
        reference_mesh_runtime_path=q['reference_mesh_runtime_path'],exterior_faces=q['exterior_faces'],
        prepared_case=a.preparation,prepared_exodus_sha256=sha(field),mpi_ranks=1,
        iteration_target_preparation_gates={str(path):sha(path) for path in gates},pressure_row_qualification_run_only=True)
    mesh_metadata=measured_metadata(p,field)
    p.update(mesh_metadata['parameters'])
    with Dataset(Path('build/reference-model/wilson-landis')/(a.source+'.e')) as source_fields:
        source_times=[float(t/run['parameters']['time_scale']) for t in source_fields['time_whole'][:]]
    paths=[Path(__file__),*dependencies(),source,prep_path,*gates,original,deck,field,Path(q['reference_mesh_runtime_path']),Path('build/reference-model/wilson-landis')/(a.source+'.e')]
    record=dict(scope=__doc__,measured_mesh_metadata=mesh_metadata,input_only_verified=True,application_executed=False,source_execution=a.source,
        parameters=p,deck=str(deck),only_input_changes=['mesh file','own prepared displacement/damage fields','own prepared modal amplitudes'],
        exact_prepared_modal_values=modes,coarse_solution_used=False,own_six_physical_audits_required=True,
        hydraulic_or_spatial_convergence_verified=False,
        actual_source_core_width=run['parameters']['core_half_width'],actual_prepared_core_width=q['core_half_width'],
        source_saved_normalized_times=source_times,
        bindings={str(path):sha(path) for path in paths})
    output=E/(a.name+'-input.json');assert not output.exists();output.write_text(json.dumps(record,indent=2)+'\n');print(output,flush=True)

if __name__=='__main__':main()
