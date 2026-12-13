"""Run the existing six physical gates with clock-qualified mass/work readers."""
from pathlib import Path
import argparse,os,subprocess,sys,types

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--cpu',type=int,required=True);a=p.parse_args();script=Path(__file__).with_name('audit_kgd_with_constraint_work_r3.py');namespace=dict(__name__='clock_qualified_suite',__file__=str(script));exec(compile(script.read_text(),str(script),'exec'),namespace)
    run=subprocess.run
    def assigned(command,**kwargs):
        target=Path(command[1]);wrapper='validation/reference_model/wilson_landis/run_clock_qualified_kgd_audit_r2.py' if target.name in ['audit_kgd_stable_enrichment_mass.py','audit_direct_circular_precision_stricter_damage.py','diagnose_matrix_volume_storage.py'] else 'validation/reference_model/run_audit_on_assigned_cpu.py'
        wrapped=[sys.executable,wrapper,'--cpu',str(a.cpu),*command[1:]];environment=dict(kwargs.get('env',os.environ));environment.update(PYTHONPATH=str(target.resolve().parent)+os.pathsep+environment.get('PYTHONPATH',''),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');kwargs['env']=environment;return run(wrapped,**kwargs)
    namespace['subprocess']=types.SimpleNamespace(run=assigned);sys.argv=[str(script),a.case];namespace['main']()

if __name__=='__main__':main()
