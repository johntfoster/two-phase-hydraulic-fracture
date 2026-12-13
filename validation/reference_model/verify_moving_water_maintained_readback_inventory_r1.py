"""Check all saved zero-advance variables, distinguishing solver counters."""
from pathlib import Path
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from mpi_case_runner import sha


def main():
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model')
    vp=E/'localwell-moving-water-maintained-zero-readback-r1-verification.json'
    verified=json.loads(vp.read_text());assert verified['passed'] and verified['zero_new_advances']
    for p,h in verified['bindings'].items():assert sha(p)==h,p
    source=B/(verified['source_case']+'.e');target=B/(verified['case']+'.e')
    records=[];static=[];physical_globals={};counters={}
    with Dataset(source) as a,Dataset(target) as b:
        assert set(a.variables)==set(b.variables) and set(a.dimensions)==set(b.dimensions)
        td=a['time_whole'].dimensions[0]
        for key in a.dimensions:
            if key!=td:assert len(a.dimensions[key])==len(b.dimensions[key]),key
        for key,v in a.variables.items():
            w=b[key];assert v.dimensions==w.dimensions and v.dtype==w.dtype,key
            if td in v.dimensions:
                index=v.dimensions.index(td);aa=[slice(None)]*v.ndim;bb=aa.copy();aa[index]=-1;bb[index]=0
                av,bv=v[tuple(aa)],w[tuple(bb)]
                np.testing.assert_array_equal(np.ma.getmaskarray(av),np.ma.getmaskarray(bv),err_msg=key)
                error=float(np.max(abs(np.ma.filled(av-bv,0)))) if av.size else 0.
                records.append(dict(variable=key,maximum_absolute_difference=error))
                if key!='vals_glo_var':assert error==0,key
            elif key not in ['qa_records','info_records']:
                np.testing.assert_array_equal(v[:],w[:],err_msg=key);static.append(key)
        names=list(chartostring(a['name_glo_var'][:]))
        for i,name in enumerate(names):
            left,right=float(a['vals_glo_var'][-1,i]),float(b['vals_glo_var'][0,i])
            row=dict(source=left,readback=right,absolute_difference=abs(left-right))
            if name in ['linear_iterations','nonlinear_iterations']:
                counters[str(name)]=row;assert right==0
            else:
                assert left==right,name;physical_globals[str(name)]=row
    out=E/'localwell-moving-water-maintained-zero-readback-r1-inventory.json';assert not out.exists()
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,case=verified['case'],source_case=verified['source_case'],
        saved_variable_inventory_exact=True,all_time_dependent_variables=records,
        exact_static_variables=static,physical_global_values=physical_globals,
        recomputed_zero_step_solver_counters=counters,physical_saved_fields_exact=True,
        excluded_qa_and_info_strings_are_file_generation_metadata=True,
        native_internal_history_or_advance_qualified=False,physical_propagation_verified=False,
        opening_resolution_verified=False,bindings={str(p):sha(p) for p in [Path(__file__),vp,source,target]}),indent=2)+'\n')
    print(out,len(records),len(physical_globals),counters)


if __name__=='__main__':main()
