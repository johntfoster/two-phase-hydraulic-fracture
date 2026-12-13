"""Check profile parity on full histories and loaded converted histories."""
from pathlib import Path
import json
import numpy as np
from circular_kgd_fields import Fields,basis
from rectangular_core_lookup import RectangularCore
from verify_kgd_bracket_prefix import checked,sha

def main():
    E=Path('validation/evidence/reference-model')
    names=['KGD-fine-third-window-original-extractor-r1','KGD-fine-third-window-unloaded-reference-profiles-r1','KGD-fine-converted-unloaded-reference-profiles-r1']
    paths=[E/(name+'.json') for name in names];original,full,converted=[checked(path) for path in paths]
    a={key:value for key,value in original.items() if key!='bindings'}
    b={key:value for key,value in full.items() if key not in ['bindings','unloaded_displacement_reference']}
    assert a==b,'Full-history extraction changed'
    # Output indices differ because one file has 30 states and the other two.
    assert {key:value for key,value in full['endpoint_diagnostic'].items() if key!='state'}=={key:value for key,value in converted['endpoint_diagnostic'].items() if key!='state'},'Loaded-history endpoint differs'
    reference=converted['unloaded_displacement_reference'];assert reference['time']==0 and reference['state']==0
    config_path=E/'KGD-fine-latest-saved-state-n4-r1-input.json';config=checked(config_path)
    f=Fields(config['source_case']);core=RectangularCore(f.X,f.p['core_half_width'],f.p['core_height'])
    bias=[]
    for trace in full['endpoint_diagnostic']['traces']:
        xx=np.asarray(trace['reference_x']);elements,xi,zeta=core.locate(xx,trace['reference_y'])
        N=basis(xi,zeta)[0]
        loaded=np.einsum('en,eni->ei',N,f.u[config['initial_index'],elements])
        unloaded=np.einsum('en,eni->ei',N,f.u[0,elements])
        bias.append(float(np.max(abs(loaded[:,1]-unloaded[:,1]))/f.p['opening_scale']))
    assert max(bias)>1e-6,'Negative control has no loaded opening'
    paths += [Path(__file__),config_path,f.receipt_path,f.exodus,Path(__file__).with_name('extract_graded_circular_kgd_profiles.py'),Path(__file__).with_name('extract_graded_circular_kgd_profiles_r2.py')]
    output=E/'KGD-unloaded-profile-reference-controls-r1.json';assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,full_history_all_existing_result_fields_exact=True,converted_history_endpoint_all_profile_fields_exact=True,unloaded_reference=reference,incorrect_loaded_reference_maximum_comparison_uy_bias=max(bias),incorrect_loaded_reference_bias_by_transverse_trace=bias,physical_surface_trace_verified=False,full_KGD_agreement_verified=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,max(bias),flush=True)
if __name__=='__main__':main()
