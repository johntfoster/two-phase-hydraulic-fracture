"""Diagnose the damage-bound classification window in two solved KGD states.

Capture the unmodified common audit's assembled local and gradient forces.
Reclassify the same raw forces at several bound windows without changing a
saved field or an acceptance gate. This is a precision diagnostic, not a new
physical qualification or permission to relabel the strict field comparison.
"""
from pathlib import Path
import builtins,inspect,json,os,types
import numpy as np
import verify_saved_damage_kkt as original
import verify_saved_damage_kkt_blockwise as reader
from verify_kgd_bracket_prefix import checked,sha

def main():
    os.sched_setaffinity(0,{10});E=Path('validation/evidence/reference-model');cases=['KGD-main-predictor-one-step-r1','KGD-main-predictor-active1e-12-one-step-r1'];records=[];paths=[Path(__file__),Path(original.__file__),Path(reader.__file__)]
    for case in cases:
        r=checked(E/(case+'.json'));assert r['exit_code']==0 and r['all_ranks_library_verified'];captured={}
        def capture(*args,**kwargs):
            if 'damage_KKT_divided_by_Gc' in kwargs:
                frame=inspect.currentframe().f_back;values=frame.f_locals
                for key in ['vertices','d','lo','fixed']:captured[key]=values[key].copy()
                captured['force']=(values['local']+values['grad'])[values['vertices']].copy()
                captured['Gc']=values['p']['Gc'];captured['scaling']=values['scaling']
                del frame
            return builtins.dict(*args,**kwargs)
        context=dict(original.audit.__globals__,read=reader.read_bulk,dict=capture)
        audit=types.FunctionType(original.audit.__code__,context);assert audit.__code__.co_code==original.audit.__code__.co_code
        record=audit(case,case,False,-2,None);assert record['passed'] and captured
        d,lo,R,fixed=[captured[k] for k in ['d','lo','force','fixed']];sweep=[]
        for epsilon in [1e-8,1e-10,1e-12,0.]:
            v=R.copy();lower=(d<=lo+epsilon)&(v>0);upper=(d>=1-epsilon)&(v<0);v[lower|upper|fixed]=0
            sweep.append(dict(bound_classification_window=epsilon,scaled_inactive_L2=float(np.linalg.norm(v)*captured['scaling']),maximum_inactive_force_over_Gc=float(np.max(abs(v))/captured['Gc']),lower_classified_nodes=int(np.count_nonzero(lower&~fixed)),upper_classified_nodes=int(np.count_nonzero(upper&~fixed))))
        np.testing.assert_allclose(sweep[0]['scaled_inactive_L2'],record['common_scaled_inactive_damage_l2'],rtol=0,atol=0)
        positive=~fixed&(R>0);negative=~fixed&(R<0)
        product=np.zeros_like(R);product[positive]=(d-lo)[positive]*R[positive];product[negative]=(1-d)[negative]*(-R[negative])
        vertex=int(np.argmax(product));records.append(dict(case=case,original_common_audit_passed=True,original_bound_classification_window=record['common_bound_classification_tolerance'],classification_sweep=sweep,maximum_bound_complementarity_product_over_Gc=float(np.max(product)/captured['Gc']),maximum_product_node=int(captured['vertices'][vertex]),original_common_scaled_inactive_damage_L2=record['common_scaled_inactive_damage_l2']))
        paths += [E/(case+'.json'),*map(Path,record['bindings'])]
        print(case,sweep,flush=True)
    result=dict(scope=__doc__,records=records,original_audit_bytecode_unchanged=True,raw_force_assembly_unchanged=True,original_gates_unchanged=True,saved_fields_unchanged=True,physical_qualification_or_production_adoption_established=False,bindings={str(p):sha(p) for p in dict.fromkeys(paths)})
    out=E/'KGD-main-predictor-active1e-12-window-diagnostic-r1.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
