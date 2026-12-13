"""Reconstruct finite water-volume increments in fixed initial-damage regions."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Data,evaluate
from verify_fracture_transport import shapes
from analyze_kgd import fields,EVIDENCE


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('case');parser.add_argument('--audit',required=True);args=parser.parse_args()
    path=EVIDENCE/(args.case+'.json');run=json.loads(path.read_text());p=run['parameters']
    assert run['exit_code']==0 and p.get('water_bulk',0.)==0.
    audit_path=EVIDENCE/(args.audit+'.json');audit=json.loads(audit_path.read_text())
    assert audit['case']==args.case and audit['execution_receipt_sha256']==digest(path)
    assert audit['maximum_global_mass_defect']<1e-8 and audit['maximum_element_mass_rate_defect']<3e-8
    state=fields(args.case);assert audit['exodus_sha256']==state['exodus_sha256']
    root=args.case;bindings={str(path):digest(path),str(audit_path):digest(audit_path)}
    while True:
        rp=EVIDENCE/(root+'.json');r=json.loads(rp.read_text());bindings[str(rp)]=digest(rp)
        parent=r['parameters'].get('restart_from')
        if not parent:break
        assert r['source_checkpoint_unchanged'];root=parent
    initial=fields(root)
    assert np.array_equal(initial['xy'],state['xy']) and np.array_equal(initial['conn'],state['conn'])
    for label,s in [('initial',initial),('final',state)]:
        bindings[str(Path('build/reference-model/wilson-landis')/((root if label=='initial' else args.case)+'.e'))]=s['exodus_sha256']
    conn=state['conn'];xy=state['xy'][conn];widths=np.ptp(xy[:,:4],axis=1);areas=widths.prod(axis=1)
    data=Data(G=np.array([p['G'],0]),K=np.array([p['K'],0]),Ks=np.array([p['K_s'],1]),
        phi0=np.array([p['reference_solid_fraction'],0]),rho0=np.ones(4),fluid_bulk=np.zeros(2),
        Gc=np.array([p['Gc']/p['reference_solid_fraction'],0]),ell=np.full(2,p['ell_s']),shape=np.full(2,1.01),capillary_offset=0,capillary_curvature=0)
    selected=[]
    for s,index in [(initial,0),(state,-1)]:
        n=s['nodal'];selected.append(dict(u=np.stack([n['ux'][index,conn],n['uy'][index,conn]],axis=-1),
            d=n['d'][index,conn],p=n['pw'][index,conn],cell=s['elemental']['pressure_cell'][index],
            compiled=s['elemental']['water_mass_cell'][index]))
    nodes,weights=np.polynomial.legendre.leggauss(3);reconstructed=np.zeros((2,len(conn)))
    total=np.zeros(3);thresholds=(.01,.1,.5);near={threshold:np.zeros(4) for threshold in thresholds}
    point_identity_defect=0.
    for e in range(len(conn)):
        for x,wx in zip(nodes,weights):
            for y,wy in zip(nodes,weights):
                q2,g2,q1,g1=shapes(x,y,2.);g2=g2*2/widths[e];g1=g1*2/widths[e];values=[]
                for index,s in enumerate(selected):
                    F=np.eye(3);F[:2,:2]+=s['u'][e].T@g2
                    damage=q1@s['d'][e,:4];pressure=q1@s['p'][e,:4]+s['cell'][e]
                    physical=evaluate(F,damage,np.r_[g1.T@s['d'][e,:4],0],pressure,0.,data)
                    J=np.linalg.det(F);mineral=p['reference_solid_fraction']*physical['volumes'][0];water=physical['masses'][1]
                    point_identity_defect=max(point_identity_defect,abs(water-(J-mineral)))
                    reconstructed[index,e]+=wx*wy/4*water
                    values.append(np.array([J,mineral,water]))
                increment=(values[1]-values[0])*areas[e]*wx*wy/4
                total+=increment
                for threshold in thresholds:
                    if q1@selected[0]['d'][e,:4]>=threshold:
                        near[threshold][:3]+=increment;near[threshold][3]+=areas[e]*wx*wy/4
    assert point_identity_defect<2e-14
    material_defect=max(float(np.max(abs(reconstructed[i]-s['compiled']))) for i,s in enumerate(selected));assert material_defect<2e-10
    elapsed=float(state['times'][-1]-initial['times'][0]);injected=p['source_quarter_rate']*elapsed
    assert abs(total[2]-injected)<1e-8
    assert abs(total[2]-(total[0]-total[1]))<1e-10
    assert abs(total[0])<1e-9,'Closed boundary should preserve total current volume'
    regions=[]
    for threshold,values in near.items():
        far=total-values[:3]
        regions.append(dict(initial_damage_threshold=threshold,near_reference_area=values[3],
            near_current_volume_change=values[0],near_mineral_volume_change=values[1],near_water_volume_change=values[2],
            far_current_volume_change=far[0],far_mineral_volume_change=far[1],far_water_volume_change=far[2],
            far_water_change_over_injected_volume=far[2]/injected))
    result=dict(scope='Actual finite incompressible-water inventory decomposition into total and mineral volumes, at fixed initial-damage quadrature masks; no interpretation as pressure-only storage or convergence',
        case=args.case,initial_case=root,final_time=float(state['times'][-1]),parameters=p,injected_quarter_volume=injected,
        current_volume_change=total[0],mineral_volume_change=total[1],water_volume_change=total[2],global_volume_defect=abs(total[2]-injected),
        point_identity_defect=point_identity_defect,compiled_cell_mass_defect=material_defect,regions=regions,bindings=bindings,
        normalization='Single conserved solid: reference water volume J minus reference solid fraction times intrinsic mineral volume ratio. Reference density is one.',
        region_definition='Three-point volume quadrature; fixed initial interpolated damage, not a moving crack boundary. Signed changes may be negative due to redistribution.',
        driver_sha256=digest(Path(__file__)),reference_model_sha256=digest(Path('validation/reference_model/model.py')))
    target=EVIDENCE/(args.case+'-inventory-partition.json');target.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
