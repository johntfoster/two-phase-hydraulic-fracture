"""Read KGD endpoints with the input's qualified clock synchronization rule.

Change only the metadata endpoint guard of the precise mass/work field reader.
All fields, times, physical audit arithmetic and physical thresholds remain
unchanged. Preserve failed outputs with the same reader provenance.
"""
from pathlib import Path
import argparse,json,math,os,re,runpy,sys
from verify_kgd_bracket_prefix import sha


def qualify_clock(actual,requested,tolerance,tau):
    scale=max(1.,abs(actual),abs(requested));ulp=math.ulp(scale)
    assert tolerance>0 and tolerance/tau<1e-12
    allowed=min(tolerance,max(1e-10,16*ulp))
    error=abs(actual-requested);assert error<=allowed,(actual,requested,error,allowed)
    return dict(actual_saved_end=actual,requested_end=requested,absolute_difference=error,declared_absolute_clock_tolerance=tolerance,maximum_allowed_clock_difference=allowed,ULP_at_endpoint=ulp,normalized_difference=error/tau,physical_or_nonlinear_tolerances_changed=False)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cpu',type=int,required=True);p.add_argument('script');p.add_argument('arguments',nargs=argparse.REMAINDER);a=p.parse_args();os.sched_setaffinity(0,{a.cpu})
    script=Path(a.script).resolve();assert script.name in ['audit_kgd_stable_enrichment_mass.py','audit_direct_circular_precision_stricter_damage.py','diagnose_matrix_volume_storage.py']
    import audit_direct_circular_precision_stricter_damage as direct
    from circular_kgd_fields import Fields
    checks=[]
    def initialize(self,case):
        path=Path('validation/evidence/reference-model')/(case+'.json');run=json.loads(path.read_text());assert run['exit_code']==0 and run['all_ranks_library_verified'];q=run['parameters'];assert q['beta_s']==0 and q['stage']=='coupled_loading' and q['grain_compliance_choice']=='explicit_zero'
        for source,digest in run['bindings'].items():assert sha(source)==digest,source
        Fields.__init__(self,case)
        deck=Path(run['command'][run['command'].index('-i')+1]);values=re.findall(r'^  timestep_tolerance = (.+)$',deck.read_text(),re.M);assert len(values)==1
        tolerance=float(values[0]);assert tolerance==q['timestep_tolerance']
        checks.append(qualify_clock(float(self.times[-1]),q['end'],tolerance,q['time_scale']))
        assert sha(self.exodus)==run['bindings'][str(self.exodus)]
    direct.DirectExtendedFields.__init__=initialize
    sys.argv=[str(script),*a.arguments];name=a.arguments[a.arguments.index('--name')+1];out=Path('validation/evidence/reference-model')/(name+'.json');assert not out.exists()
    try:
        namespace=dict(__name__='clock_qualified_original_auditor',__file__=str(script))
        exec(compile(script.read_text(),str(script),'exec'),namespace)
        namespace['DirectExtendedFields']=direct.DirectExtendedFields
        namespace['main']()
    finally:
        if out.exists():
            r=json.loads(out.read_text());r.update(reader_extension=__doc__,endpoint_clock_checks=checks,physical_fields_or_times_changed=False,original_mass_work_audit_bodies_unchanged=True,original_storage_audit_body_unchanged=True);r['bindings'][str(Path(__file__))]=sha(__file__);out.write_text(json.dumps(r,indent=2)+'\n')

if __name__=='__main__':main()
