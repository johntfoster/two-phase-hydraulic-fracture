"""Run the KGD suite with exact inherited damage and constraint-work records.

The original physical audit bodies and thresholds remain unchanged. Reassemble
all new intervals; reuse old records only after exact prefix and raw-work
comparisons. Mass, domain and storage still run on the full target. Raw exterior work
checks still cover every state; its unchanged bulk prefix is reused only
after exact field and independently assembled mass-power comparisons.
"""
from pathlib import Path
import argparse,os,subprocess,sys,types
from verify_kgd_bracket_prefix import checked

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--source',required=True);p.add_argument('--cpu',type=int,required=True);a=p.parse_args();E=Path('validation/evidence/reference-model')
    integration=checked(E/'KGD-inherited-raw-work-r2-integration-control-r1.json')
    assert integration['optimization_qualification_passed'] and integration['complete_physical_result_equality']['passed']
    assert integration['raw_failure_status_preserved']
    assert checked(E/'KGD-inherited-constraint-work-two-case-control-r1.json')['passed']
    assert checked(E/'KGD-main-iteration80-inherited-history-control-r1.json')['full_reassembly_comparison']['passed']
    history=a.case+'-original-audits-r2-damage-history'
    subprocess.run([sys.executable,'validation/reference_model/wilson_landis/verify_saved_damage_history_inherited_r1.py',a.case,'--source',a.source,'--name',history,'--cpu',str(a.cpu)],check=True)
    script=Path(__file__).with_name('audit_kgd_with_constraint_work_r3.py');namespace=dict(__name__='inherited_physical_suite',__file__=str(script));exec(compile(script.read_text(),str(script),'exec'),namespace);run=subprocess.run
    def assigned(command,**kwargs):
        target=Path(command[1]);environment=dict(kwargs.get('env',os.environ));environment.update(PYTHONPATH=str(target.resolve().parent)+os.pathsep+environment.get('PYTHONPATH',''),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');kwargs['env']=environment
        if target.name=='audit_direct_circular_precision_stricter_damage.py':
            parser=argparse.ArgumentParser()
            parser.add_argument('case');parser.add_argument('--damage-gate',required=True)
            parser.add_argument('--mode',choices=['work'],required=True)
            parser.add_argument('--mass',required=True);parser.add_argument('--name',required=True)
            command_args=parser.parse_args(command[2:])
            assert command_args.case==a.case
            damage=checked(E/(command_args.damage_gate+'.json'))
            assert damage['passed'] and damage['case']==a.case
            wrapped=[sys.executable,'validation/reference_model/wilson_landis/audit_kgd_raw_work_inherited_r2.py',
                a.case,'--source',a.source,'--mass',command_args.mass,'--name',command_args.name,'--cpu',str(a.cpu)]
        elif target.name=='verify_kgd_constraint_work_r2.py':
            wrapped=[sys.executable,'validation/reference_model/run_audit_on_assigned_cpu.py','--cpu',str(a.cpu),'validation/reference_model/wilson_landis/verify_kgd_constraint_work_inherited_r1.py',*command[2:],'--source',a.source]
        else:
            wrapper='validation/reference_model/wilson_landis/run_clock_qualified_kgd_audit_r2.py' if target.name in ['audit_kgd_stable_enrichment_mass.py','audit_direct_circular_precision_stricter_damage.py','diagnose_matrix_volume_storage.py'] else 'validation/reference_model/run_audit_on_assigned_cpu.py'
            wrapped=[sys.executable,wrapper,'--cpu',str(a.cpu),*command[1:]]
        return run(wrapped,**kwargs)
    namespace['subprocess']=types.SimpleNamespace(run=assigned);sys.argv=[str(script),a.case];namespace['main']()

if __name__=='__main__':main()
