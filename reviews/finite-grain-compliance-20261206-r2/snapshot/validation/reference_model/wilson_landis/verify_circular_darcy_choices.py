"""Published Darcy choices, preserved default inputs and native physics guards."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,subprocess,sys
from types import SimpleNamespace

import circular_kgd as current


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);a=parser.parse_args()
    output=Path('validation/evidence/reference-model')/(a.name+'.json');assert not output.exists()
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;assert not runtime.exists();runtime.mkdir()
    old_path=Path('.agent-runtime/hydraulic-small-opening-cohort-r2/validation/reference_model/wilson_landis/circular_kgd.py')
    assert sha(old_path.with_name('kgd.py'))==sha(Path(__file__).with_name('kgd.py'))
    spec=importlib.util.spec_from_file_location('frozen_circular_baseline',old_path);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    settings=dict(opening_scale=.01,dt=1e-5,end=2e-5,half_width=9.,spacing=.5,radius=30.,radial_cells=12,
        modes=4,regime='viscosity',porosity=.001,biot=.01,permeability=1e-12,
        nl_abs_tol=1e-11,nl_rel_tol=1e-10,time_stepper='constant',dtmax=None,exterior_bulk='drained')
    def build(module,name,exponent=None):
        directory=runtime/name;directory.mkdir();options=dict(settings)
        if exponent is not None:options['darcy_exponent']=exponent
        parts,tail,parameters=module.decks(directory,SimpleNamespace(**options))
        normalized=lambda text:text.replace(str(directory.resolve()),'<RUNTIME>')
        return parts,parameters,normalized(module.render(parts,tail)),normalized((directory/'prepare.i').read_text()),directory
    old_parts,old_parameters,old_flow,old_prep,old_dir=build(old,'frozen-default')
    parts,parameters,flow,prep,directory=build(current,'current-default',8)
    assert flow==old_flow and prep==old_prep and parameters==old_parameters
    assert sha(directory/'disk.msh')==sha(old_dir/'disk.msh')
    records=[]
    for exponent in [4,6,8]:
        parts,parameters,flow,prep,directory=build(current,'exponent-'+str(exponent),exponent)
        assert parameters['darcy_exponent']==exponent
        assert parts['Materials']['flow']['wilson_landis_drag_exponent']==exponent
        assert prep==old_prep and sha(directory/'disk.msh')==sha(old_dir/'disk.msh')
        expected=old_flow.replace('wilson_landis_drag_exponent = 8','wilson_landis_drag_exponent = '+str(exponent))
        assert flow==expected
        records.append(dict(exponent=exponent,exterior_modes=parameters['modes'],only_changed_flow_input='wilson_landis_drag_exponent',preparation_and_mesh_unchanged=True))
    # Reject incompatible physics before an application/checkpoint is started.
    guard_name=a.name+'-native-exponent-guard'
    command=[sys.executable,str(Path(current.__file__)),'--name',guard_name,'--opening-scale','.01',
        '--darcy-exponent','4','--restart-from','circular-kgd-hydraulic-eta0p01-nltol1em11-two-step-r1',
        '--end','.00003','--nl-abs-tol','1e-11','--nl-rel-tol','1e-10']
    completed=subprocess.run(command,capture_output=True,text=True)
    log=runtime/'native-exponent-guard.log';log.write_text(completed.stdout+completed.stderr)
    assert completed.returncode!=0 and 'AssertionError: darcy_exponent' in completed.stderr
    assert not list((runtime.parent/guard_name).glob('*handle.json'))
    paths=[Path(__file__),Path(current.__file__),old_path,Path(__file__).with_name('kgd.py'),log,
        Path('validation/evidence/reference-model/circular-kgd-hydraulic-eta0p01-nltol1em11-two-step-r1.json')]
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,choices=records,
        normalized_default_flow_sha256=hashlib.sha256(old_flow.encode()).hexdigest(),default_flow_preparation_mesh_and_parameters_preserved=True,
        native_exponent_change_rejected_before_application=True,guard_exit_code=completed.returncode,
        new_simulation_or_figure_agreement_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(output)


if __name__=='__main__':main()
