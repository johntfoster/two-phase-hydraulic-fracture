"""Reflection diagnostics for single-owner point and finite-size source fixtures."""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from netCDF4 import Dataset,chartostring
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--point-traces',action='store_true');args=parser.parse_args()
    root=Path('validation/evidence/reference-model');records=[];maps=[]
    for kind in ['water','gas-water']:
        pair=[]
        for source in (['legacy_single_owner','arithmetic'] if args.point_traces else ['point-owner','finite-well']):
            name=f'point-trace-{source}-{kind}-n8-smoke' if args.point_traces else f'{source}-{kind}-n8-smoke'
            rp=root/(name+'.json');run=json.loads(rp.read_text())
            assert run['exit_code']==0
            ip=Path('.agent-runtime/reference-model')/(name+'.i')
            assert digest(ip)==run['input_sha256']
            p=run['parameters'];assert p['cells']==8 and p['dt']==.01 and p['end']==.04
            path=Path('build/reference-model')/(name+'.e')
            with Dataset(path) as mesh:
                times=np.asarray(mesh['time_whole'][:]);k=int(np.argmin(abs(times-.04)));assert abs(times[k]-.04)<1e-12
                xy=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T
                conn=np.asarray(mesh['connect1'][:])-1;centers=xy[conn[:,:4]].mean(axis=1)
                nn=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
                nod={f:np.asarray(mesh[f'vals_nod_var{nn.index(f)+1}'][k]) for f in ['ux','uy','d','pw','vwx','vwy','vgx','vgy','sg'] if f in nn}
                pe=np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][k])
                se=np.asarray(mesh[f'vals_elem_var{en.index("saturation_cell")+1}eb1'][k]) if 'saturation_cell' in en else None
            pressure=nod['pw'][conn[:,:4]].mean(axis=1)+pe
            center_fields={'total_pressure_at_cell_center':pressure}
            if se is not None:center_fields['total_saturation_at_cell_center']=nod['sg'][conn[:,:4]].mean(axis=1)+se
            metrics=[]
            for axis in [0,1]:
                reflected=xy.copy();reflected[:,axis]=6-reflected[:,axis]
                lookup={tuple(np.round(v,10)):i for i,v in enumerate(xy)}
                permutation=np.array([lookup[tuple(np.round(v,10))] for v in reflected])
                for field in nod:
                    sign=-1 if (field in ['ux','vwx','vgx'] and axis==0) or (field in ['uy','vwy','vgy'] and axis==1) else 1
                    absolute=float(np.max(abs(nod[field]-sign*nod[field][permutation])))
                    metrics.append({'reflection_axis':axis,'field':field,'absolute_defect':absolute,
                        'defect_over_peak_field':absolute/max(float(np.max(abs(nod[field]))),1e-30)})
                reflected=centers.copy();reflected[:,axis]=6-reflected[:,axis]
                lookup={tuple(np.round(v,10)):i for i,v in enumerate(centers)}
                permutation=np.array([lookup[tuple(np.round(v,10))] for v in reflected])
                for field,values in center_fields.items():
                    absolute=float(np.max(abs(values-values[permutation])))
                    metrics.append({'reflection_axis':axis,'field':field,
                        'absolute_defect':absolute,'defect_over_peak_field':absolute/max(float(np.max(abs(values))),1e-30)})
            if source in ['finite-well','arithmetic']:assert max(r['defect_over_peak_field'] for r in metrics)<1e-8
            else:assert max(r['defect_over_peak_field'] for r in metrics if r['field'] in ['ux','uy'])>.1
            record={'case':name,'kind':kind,'source':source,'time':float(times[k]),'metrics':metrics,
                'library_sha256':run['library_sha256'],'receipt_sha256':digest(rp),'exodus_sha256':digest(path)}
            records.append(record);pair.append((pressure,centers,source))
        maps.append((kind,pair))
    assert len({r['library_sha256'] for r in records})==1
    if args.point_traces:
        for kind in ['water','gas-water']:
            paths=[Path('.agent-runtime/reference-model')/f'point-trace-{source}-{kind}-n8-smoke.i' for source in ['legacy_single_owner','arithmetic']]
            assert paths[0].read_text().replace('    point_trace = legacy_single_owner\n','')==paths[1].read_text()
    fig,axes=plt.subplots(2,2,figsize=(9,8),layout='constrained')
    for row,(kind,pair) in enumerate(maps):
        limit=max(float(np.max(abs(v[0]))) for v in pair)
        for column,(pressure,centers,source) in enumerate(pair):
            grid=np.empty((8,8))
            for value,point in zip(pressure,centers):grid[int(point[1]/.75),int(point[0]/.75)]=value
            artist=axes[row,column].imshow(grid,origin='lower',extent=[0,6,0,6],vmin=-limit,vmax=limit,cmap='RdBu_r')
            label={'legacy_single_owner':'Single-owner trace','arithmetic':'Arithmetic trace','point-owner':'Single-owner trace','finite-well':'Finite-size source'}.get(source,source)
            axes[row,column].set(title=kind+': '+label,xlabel='Reference X',ylabel='Reference Y')
            fig.colorbar(artist,ax=axes[row,column],label='Total pressure at cell center')
    fig.suptitle('Point-source trace correction at t = 0.04; same point, rates, finite law and compiled library' if args.point_traces else 'Injection-source symmetry diagnostic at t = 0.04; same finite law and compiled library')
    caption='Only the numerical point trace changes; all other input bytes agree. The arithmetic trace restores reflection symmetry.\nThis four-step diagnostic does not establish propagation convergence.' if args.point_traces else 'Equal injected phase masses; source support differs. The single-owner point trace assigns the DG source to one cell.\nThis diagnostic does not establish mesh convergence.'
    fig.supxlabel(caption,fontsize=8)
    name='point-source-trace-correction' if args.point_traces else 'injection-source-symmetry-diagnostic'
    artifact=Path('build/reference-model')/(name+'.pdf');fig.savefig(artifact);plt.close(fig)
    scope='Fresh same-library arithmetic/legacy point-trace comparison; identical other input bytes and fixed point support. No mesh-convergence claim.' if args.point_traces else 'Fresh same-library reflection diagnostic; finite-size source and single-owner point source are different spatial forcings; source support is a confounder.'
    result={'scope':scope,
        'records':records,'artifact':str(artifact),'artifact_sha256':digest(artifact),'driver_sha256':digest(__file__)}
    (root/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(records,indent=2))


if __name__=='__main__':main()
