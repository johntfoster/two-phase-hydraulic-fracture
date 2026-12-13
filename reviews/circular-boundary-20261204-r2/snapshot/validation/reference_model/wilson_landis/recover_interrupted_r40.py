"""Bind the interrupted fine-mesh accepted prefix to its exact pinned input.

This receipt supplies no successful execution or continuous-loader claim.
"""
from pathlib import Path
import csv
import datetime
import hashlib
import importlib.util
import json
import sys


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    name='kgd-printed-viscosity-corner-R40-h0p2-lobatto7-recovery-ready-mpi4-preflight'
    root=Path('.agent-runtime/domain-recovery-ready-cohort')
    manifest=json.loads((root/'manifest.json').read_text())
    assert all(digest(root/p)==h for p,h in manifest['source_sha256'].items())
    source=root/'validation/reference_model/wilson_landis/kgd.py'
    sys.path.insert(0,str(source.parent.resolve()))
    spec=importlib.util.spec_from_file_location('recovered_r40_generator',source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    regen=Path('.agent-runtime/recovered-r40-l7-exact-regeneration.i');assert not regen.exists()
    parameters=module.generate(regen,regime='viscosity',spacing=.2,radius=40.,exponent=8,
        dt=.000125,end=.001,line_search='bt',porosity=.01,biot=.02,aperture_estimator='corner',
        refined_length=15.,printed_trace=True,mumps_workspace_percent=400,
        quadrature_order='ELEVENTH',quadrature_type='GAUSS_LOBATTO',recover_function_domain_errors=True)
    parameters['mpi_ranks']=4
    actual=Path('.agent-runtime/reference-model/wilson-landis')/(name+'.i')
    assert regen.read_bytes()==actual.read_bytes()
    old=json.loads(Path('provenance/revision-20261203/recovery-ready-r40-interrupted-state-reconciliation.json').read_text())
    assert all(digest(p)==h for p,h in old['source_sha256'].items())
    handles=[2706683,2706726,2706820,2707827,2707828,2707829,2707830]
    missing={str(pid):not Path('/proc',str(pid)).exists() for pid in handles}
    assert all(missing.values())
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
            assert not (cmd[0].endswith('/four_phase_fracture-opt') and
                        'Outputs/file_base=build/reference-model/wilson-landis/'+name in cmd)
        except (OSError,UnicodeError):pass
    base=Path('build/reference-model/wilson-landis')/name
    rows=list(csv.DictReader(base.with_suffix('.csv').open()))
    assert float(rows[-1]['time'])==.0001875
    files=[actual,regen,base.with_suffix('.e'),base.with_suffix('.csv'),
           Path('.agent-runtime/reference-model/wilson-landis')/(name+'.log'),root/'manifest.json',source]
    files+=sorted(p for p in Path(str(base)+'_cp').rglob('*') if p.is_file())
    witness=dict(matching_simulation_absent=True,original_handles_missing=missing,
        observed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256={str(p):digest(p) for p in files})
    receipt=dict(case=name,scope='Reconstructed parameters from byte-identical pinned generator and input for interrupted accepted prefix only; no terminal execution code or successful target completion',
        parameters=parameters,exit_code=None,history=rows,interrupted_prefix_witness=witness,
        historical_execution_binding='Original wrapper/rank handles are absent and original terminal library-binding receipt was never written. The pinned generator reproduces the actual input byte for byte; this is independent saved-field verification, not a retrospective continuous-loader or successful-exit claim.',
        input_sha256=digest(actual),driver_sha256=digest(source),recovery_driver_sha256=digest(__file__),
        regenerated_input_sha256=digest(regen),requested_end_time=.001,last_saved_time=.0001875)
    path=Path('validation/evidence/reference-model')/(name+'-interrupted-prefix.json')
    with path.open('x') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
    print(path,len(files),'bound files',len(rows),'states')


if __name__=='__main__':
    main()
