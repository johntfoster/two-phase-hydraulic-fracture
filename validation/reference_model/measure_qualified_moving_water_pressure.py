"""Measure intrinsic pressure along the existing starter in qualified water states.

Retain every CG1/P0 trace at reference element interfaces. The measured
half-damage contour is an indicator, not an identified crack face. Neither
these pressures nor their contrast define a stress-intensity factor or a
fracture-onset test. No additional coupled simulation is performed.
"""
from pathlib import Path
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from wilson_landis.verify_kgd_bracket_prefix import checked, sha


def main():
    E=Path('validation/evidence/reference-model')
    case='localwell-n48-moving-water-native-to1-r1'
    source=E/(case+'.json');run=checked(source)
    chain_path=E/'localwell-moving-water-through1s-qualified-chain-r1.json'
    chain=checked(chain_path);assert chain['passed'] and chain['segment_physical_ledgers_passed']
    assert any(r['case']==case and r['execution_status']==0 for r in chain['segments'])
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    paths=[Path(__file__),source,chain_path]
    for path in chain['continuation_physical_reports']:
        report=checked(path)
        if path.endswith('-damage-ledger-r1.json'):
            assert report['normal_cone_ledger_passed'] and not report['existing_mechanical_gate_waived']
        else:
            assert report['passed']
        paths.append(Path(path))
    field=Path('build/reference-model')/(case+'.e');paths.append(field)
    with Dataset(field) as f:
        assert f['connect1'].elem_type=='QUAD9'
        points=np.column_stack([f['coordx'][:],f['coordy'][:]])
        corners=np.asarray(f['connect1'][:,:4],int)-1
        names=list(chartostring(f['name_nod_var'][:]))
        enames=list(chartostring(f['name_elem_var'][:]))
        gnames=list(chartostring(f['name_glo_var'][:]))
        p=np.asarray(f['vals_nod_var'+str(names.index('pw')+1)][:])
        damage=np.asarray(f['vals_nod_var'+str(names.index('d')+1)][:])
        cell=np.asarray(f['vals_elem_var'+str(enames.index('pressure_cell')+1)+'eb1'][:])
        times=np.asarray(f['time_whole'][:])
        global_pressure=np.asarray(f['vals_glo_var'][:,gnames.index('pressure')])
    X=points[corners];lo=X.min(axis=1);hi=X.max(axis=1);width=hi-lo
    assert np.all(width>0)
    areas=width.prod(axis=1)
    np.testing.assert_allclose(areas.sum(),36.,rtol=0,atol=1e-11)
    scales=run['parameters']['unit_scales_SI'];P=scales['pressure'];L=scales['length']
    assert run['parameters']['grain_compliance_choice']=='physical'
    assert run['parameters']['phase_velocity_boundary'].endswith('zero relative flow')
    mean=(areas[None,:]*(p[:,corners].mean(axis=2)+cell)).sum(axis=1)/areas.sum()
    np.testing.assert_allclose(mean,global_pressure,rtol=5e-11,atol=5e-14)

    def sample(k,x,y):
        point=np.array([x,y]);ids=np.flatnonzero(np.all((point>=lo-1e-12)&(point<=hi+1e-12),axis=1))
        assert 0<len(ids)<=4
        xi,eta=(2*(point-lo[ids])/width[ids]-1).T
        N=np.stack([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)],axis=-1)/4
        assert N.min()>-1e-10
        np.testing.assert_allclose(N.sum(axis=1),1.,rtol=0,atol=1e-14)
        affine=.4+.03*X[ids,:,0]-.02*X[ids,:,1]
        np.testing.assert_allclose((N*affine).sum(axis=1),.4+.03*x-.02*y,rtol=0,atol=2e-15)
        value=(N*p[k,corners[ids]]).sum(axis=1)+cell[k,ids]
        d=(N*damage[k,corners[ids]]).sum(axis=1)
        return dict(reference_position_m=(point*L).tolist(),elements_one_based=(ids+1).tolist(),pressure_traces_Pa=(value*P).tolist(),pressure_range_Pa=[float(value.min()*P),float(value.max()*P)],mean_of_pressure_traces_Pa=float(value.mean()*P),damage_traces=d.tolist())

    grid=np.unique(points[(np.abs(points[:,1]-3)<1e-12)&(points[:,0]>=3-1e-12),0])
    # Independent damage DOFs lie at the Q1 vertices; pressure uses those same corners.
    grid=np.unique(X[:,:,0][(np.abs(X[:,:,1]-3)<1e-12)&(X[:,:,0]>=3-1e-12)])
    records=[]
    for k,time in enumerate(times):
        line=np.array([np.mean(sample(k,float(x),3.)['damage_traces']) for x in grid])
        crossed=np.flatnonzero(line<.5);assert len(crossed) and crossed[0]>0
        i=int(crossed[0]);tip=float(grid[i-1]+(grid[i]-grid[i-1])*(line[i-1]-.5)/(line[i-1]-line[i]))
        entries=[sample(k,float(x),3.) for x in [3.,3.125,3.25,3.5,3.75,3.875,4.,4.125,4.25,4.5]]
        records.append(dict(time_s=float(time*scales['time']),reference_mean_pressure_Pa=float(mean[k]*P),reference_half_damage_indicator_x_m=tip*L,pressure_at_half_damage_indicator=sample(k,tip,3.),starter_line=entries,matrix_above_indicator=sample(k,tip,3.5),matrix_below_indicator=sample(k,tip,2.5)))
    result=dict(scope=__doc__,measured=True,case=case,qualified_interval_s=[float(times[0]*scales['time']),float(times[-1]*scales['time'])],all_saved_states_measured=True,records=records,pressure_mean_reconstruction_maximum_difference_Pa=float(np.max(abs(mean-global_pressure))*P),raw_EG_traces_retained=True,probe_affine_reconstruction_control_passed=True,pressure_samples_are_not_crack_face_tractions=True,physical_surface_or_stress_intensity_identified=False,causal_explanation_of_negligible_growth_verified=False,new_propagation_or_resolution_verified=False,coupled_simulation_performed=False,bindings={str(path):sha(path) for path in paths})
    out=E/'localwell-moving-water-through1s-seed-pressure-r1.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,json.dumps(records[-1],indent=2))


if __name__=='__main__':main()
