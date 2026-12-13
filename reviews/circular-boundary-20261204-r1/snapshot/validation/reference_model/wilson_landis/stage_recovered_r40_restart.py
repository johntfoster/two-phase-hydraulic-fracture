"""Stage a physical-field restart from the audited interrupted fine KGD prefix.

No old numerical material history is imported. A zero-step continuity probe
and resource gate must pass before any coupled advance.
"""
from pathlib import Path
import hashlib
import json
import re
import sys
from netCDF4 import Dataset, chartostring

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from kgd import generate


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    source='kgd-printed-viscosity-corner-R40-h0p2-lobatto7-recovery-ready-mpi4-preflight'
    name='kgd-printed-viscosity-R40-h0p2-L7-recovered-fields-storagewide-t0p001'
    evidence=Path('validation/evidence/reference-model')
    paths=[evidence/(source+'-interrupted-prefix.json'),
        evidence/'recovery-ready-r40-interrupted-prefix-mass-power.json',
        evidence/'recovery-ready-r40-interrupted-prefix-admissibility-admissibility-all-states.json']
    old,mass,pore=[json.loads(p.read_text()) for p in paths]
    assert old['exit_code'] is None
    assert all(digest(p)==h for p,h in old['interrupted_prefix_witness']['sha256'].items())
    assert mass['execution_receipt_sha256']==digest(paths[0])
    assert mass['maximum_global_mass_defect']<2e-8 and mass['maximum_element_mass_rate_defect']<3e-8
    assert pore['all_accepted_states_included']
    minimum=min(v['pore_fraction'] for row in pore['history'] for v in row['minimum_pore_by_entity'].values())
    assert minimum>0
    fields=Path('build/reference-model/wilson-landis')/(source+'.e')
    assert mass['exodus_sha256']==digest(fields)==pore['sha256'][str(fields)]
    with Dataset(fields) as f:
        start=float(f['time_whole'][-1]);frame=len(f['time_whole'])
        names=list(chartostring(f['name_glo_var'][:]))
        gauge=float(f['vals_glo_var'][-1,names.index('pressure_gauge')])
    assert start==.0001875
    cohort=Path('.agent-runtime/entropy-restart-cohort')
    manifest=json.loads((cohort/'manifest.json').read_text())
    assert all(digest(cohort/p)==h for p,h in manifest['files'].items())
    for relative in ['validation/reference_model/wilson_landis/kgd.py','validation/reference_model/input_file.py']:
        assert digest(relative)==manifest['files'][relative]
    library=(cohort/'moose_app/lib/libfour_phase_fracture-opt.so.0').resolve()
    assert digest(library)=='9e02c91a7ef6b58d54ad990141b363f37bd6f8049a18937ad7f1ce1b39a4e8a1'
    path=Path('.agent-runtime/reference-model/wilson-landis')/(name+'.i')
    assert not path.exists()
    p=generate(path,regime='viscosity',spacing=.2,radius=40.,exponent=8,dt=.00003125,end=.001,
        line_search='bt',porosity=.01,biot=.02,aperture_estimator='corner',refined_length=15.,
        printed_trace=True,mumps_workspace_percent=400,quadrature_order='ELEVENTH',
        quadrature_type='GAUSS_LOBATTO',recover_function_domain_errors=True)
    assert set(p)==set(old['parameters'])-{'mpi_ranks'}
    assert all(p[k]==v for k,v in old['parameters'].items() if k not in ['mpi_ranks','dt'])
    variables=['ux','uy','qx','qy','d','pw','pressure_cell']
    text=path.read_text().replace('[UserObjects]\n','[UserObjects]\n'+block('saved_state',dict(
        type='SolutionUserObject',mesh=str(fields.resolve()),timestep=frame,
        nodal_variable_order='SECOND',system_variables="'"+' '.join(variables)+"'")))
    initials={v:dict(type='SolutionIC',variable=v,solution_uo='saved_state',from_variable=v) for v in variables}
    text,n=re.subn(r'^\[ICs\]\n.*?^\[\]\n',lambda m:section('ICs',[block(k,v) for k,v in initials.items()]),text,flags=re.M|re.S)
    assert n==1
    text=text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {start:.17g}\n')
    needle='  [pressure_gauge]\n    family = SCALAR';assert needle in text
    text=text.replace(needle,f'  [pressure_gauge]\n    initial_condition = {gauge:.17g}\n    family = SCALAR',1)
    path.write_text(text)
    p.update(mpi_ranks=4,initialized_from=source,initialization='SolutionIC physical fields with fresh numerical material history',initialization_time=start)
    files=paths+[fields,path,Path(__file__),cohort/'manifest.json']
    files += [Path('validation/reference_model/wilson_landis/kgd.py'),Path('validation/reference_model/input_file.py')]
    result=dict(scope='Staged same-theory physical-field continuation, not executed or verified as a restart. Original zero-start and native numerical history are not reproduced.',case=name,parameters=p,source_minimum_sampled_pore_fraction=minimum,
        source_energy_balance_defect_fraction=mass['power_diagnostic']['integrated_energy_balance_defect']/mass['power_diagnostic']['injected_chemical_work'],
        app=str((cohort/'moose_app/four_phase_fracture-opt').resolve()),library=str(library),library_sha256=digest(library),
        input=str(path),source_fields=str(fields),bindings={str(p):digest(p) for p in files},
        required_gates=['Resource allocation: wait for four app workers without exceeding existing cap','Zero-step actual four-rank loader bindings and source-to-initial physical fields plus compiled inventory continuity','No mutation of source fields/checkpoints or frozen app sources','Only then coupled advance; full cell mass/work and all-saved-state physical-margin audit'],
        time_step_change='Initial restart step is one quarter of the original nominal step, and half its last accepted step; no constitutive, mesh, quadrature or boundary change.')
    target=evidence/'recovery-ready-r40-physical-restart-staging.json'
    with target.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(target)


if __name__=='__main__':
    main()
