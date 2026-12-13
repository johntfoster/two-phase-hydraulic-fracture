"""Apply unchanged mass/work auditors to new intervals after an exact prefix.

The read-only view begins at the qualified source's final accepted state.
Its initial field check uses that source's actual final fields. This verifies
only the new intervals, not the entire target history. It is a foundation for
explicit inherited coverage and does not replace a full-suite receipt.
"""
from pathlib import Path
import argparse,json,os,re,sys
from verify_kgd_bracket_prefix import checked,sha,compare_prefix
from run_clock_qualified_kgd_audit_r1 import qualify_clock

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',required=True);p.add_argument('--cpu',type=int,required=True);p.add_argument('script');p.add_argument('arguments',nargs=argparse.REMAINDER);a=p.parse_args();os.sched_setaffinity(0,{a.cpu});E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis');case=a.arguments[0];script=Path(a.script).resolve();assert script.name in ['audit_kgd_stable_enrichment_mass.py','audit_direct_circular_precision_stricter_damage.py']
    source_path=E/(a.source+'.json');target_path=E/(case+'.json');source,target=checked(source_path),checked(target_path);assert source['exit_code']==target['exit_code']==0 and source['all_ranks_library_verified'] and target['all_ranks_library_verified'];assert source['library_sha256']==target['library_sha256']
    for key in ['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','opening_scale','water_bulk','material_interface','printed_trace','apparent_viscosity_geometry']:
        assert source['parameters'][key]==target['parameters'][key],key
    suite_path=E/(a.source+'-constraint-audits-r3-execution.json');suite=checked(suite_path);assert suite['passed'] and suite['physical_tolerances_unchanged']
    proof=compare_prefix(B/(a.source+'.e'),B/(case+'.e'));start=proof['prefix_frames']-1;assert proof['complete_frames']>proof['prefix_frames']
    import audit_direct_circular_precision_stricter_damage as direct
    from circular_kgd_fields import Fields
    views=[]
    def initialize(self,selected):
        assert selected==case;run=checked(target_path);q=run['parameters'];assert q['beta_s']==0 and q['stage']=='coupled_loading' and q['grain_compliance_choice']=='explicit_zero';Fields.__init__(self,case)
        deck=Path(run['command'][run['command'].index('-i')+1]);values=re.findall(r'^  timestep_tolerance = (.+)$',deck.read_text(),re.M);assert len(values)==1 and float(values[0])==q['timestep_tolerance'];clock=qualify_clock(float(self.times[-1]),q['end'],float(values[0]),q['time_scale'])
        count=len(self.times);self.times=self.times[start:]
        for dictionary in [self.nodal,self.cell,self.global_values]:
            for key,value in dictionary.items():
                assert len(value)==count;dictionary[key]=value[start:]
        for key in ['u','q','stretch']:setattr(self,key,getattr(self,key)[start:])
        self.p=dict(self.p);self.p['restart_from']=a.source
        views.append(dict(source_case=a.source,global_start_state=start,global_selected_states=list(range(start,count)),actual_saved_times=self.times.tolist(),initial_field_source=a.source,metadata_endpoint_clock=clock))
    direct.DirectExtendedFields.__init__=initialize
    name=a.arguments[a.arguments.index('--name')+1];out=E/(name+'.json');assert not out.exists();sys.argv=[str(script),*a.arguments]
    try:
        namespace=dict(__name__='tail_original_auditor',__file__=str(script));exec(compile(script.read_text(),str(script),'exec'),namespace);namespace['DirectExtendedFields']=direct.DirectExtendedFields;namespace['main']()
    finally:
        if out.exists():
            assert compare_prefix(B/(a.source+'.e'),B/(case+'.e'))==proof
            r=json.loads(out.read_text());r.update(reader_extension=__doc__,tail_only_qualification=True,entire_target_history_qualified=False,prefix_proof=proof,read_only_tail_views=views,physical_fields_times_or_thresholds_changed=False,original_mass_work_audit_bodies_unchanged=True)
            r['bindings'].update({str(p):sha(p) for p in [Path(__file__),source_path,target_path,suite_path,Path('validation/reference_model/wilson_landis/run_clock_qualified_kgd_audit_r1.py')]});out.write_text(json.dumps(r,indent=2)+'\n')

if __name__=='__main__':main()
