"""Transfer the qualified hydraulic recipe to its own audited refined equilibrium.

Retain every physical and numerical input except mesh, prepared fields and
the prepared modal amplitudes. The short coupled run needs its own six audits.
"""
from pathlib import Path
import argparse,hashlib,json,re
from netCDF4 import Dataset,chartostring

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checked(path):
    r=json.loads(path.read_text())
    for p,h in r['bindings'].items():assert sha(p)==h,p
    return r

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True);parser.add_argument('--preparation',required=True)
    parser.add_argument('--preparation-summary',required=True);parser.add_argument('--name',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');run=checked(source)
    prep_path=E/(a.preparation+'.json');prep=checked(prep_path);summary=E/(a.preparation_summary+'.json');audit=checked(summary)
    assert run['exit_code']==prep['exit_code']==0 and run['all_ranks_library_verified'] and prep['all_ranks_library_verified']
    assert audit['passed'] and audit['case']==a.preparation
    assert {r['label'] for r in audit['stages']}=={'own-fine-equilibrium-solve','independent-equilibrium','independent-domain'}
    gates=[]
    for row in audit['stages']:
        path=Path(row['receipt']);r=checked(path);assert row['exit_code']==0 and r.get('passed',True);gates.append(path)
    p=dict(run['parameters']);q=prep['parameters'];assert p['stage']=='coupled_loading' and q['stage']=='mechanical_preparation'
    for key in ['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','initial_half_length','radius','modes','opening_scale']:
        assert p[key]==q[key],key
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
    p.update(name=a.name,spacing=q['spacing'],core_x_edges=q['core_x_edges'],core_y_edges=q['core_y_edges'],
        reference_mesh_runtime_path=q['reference_mesh_runtime_path'],exterior_faces=q['exterior_faces'],
        prepared_case=a.preparation,prepared_exodus_sha256=sha(field),mpi_ranks=1,
        iteration_target_preparation_gates={str(path):sha(path) for path in gates[1:]},pressure_row_qualification_run_only=True)
    paths=[Path(__file__),source,prep_path,summary,*gates,original,deck,field,Path(q['reference_mesh_runtime_path'])]
    record=dict(scope=__doc__,input_only_verified=True,application_executed=False,source_execution=a.source,
        parameters=p,deck=str(deck),only_input_changes=['mesh file','own prepared displacement/damage fields','own prepared modal amplitudes'],
        exact_prepared_modal_values=modes,coarse_solution_used=False,own_six_physical_audits_required=True,
        hydraulic_or_spatial_convergence_verified=False,bindings={str(path):sha(path) for path in paths})
    output=E/(a.name+'-input.json');assert not output.exists();output.write_text(json.dumps(record,indent=2)+'\n');print(output,flush=True)

if __name__=='__main__':main()
