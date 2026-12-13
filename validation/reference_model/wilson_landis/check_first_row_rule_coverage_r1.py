"""Measure whether the production Gauss sites sample normal compression.

Use the qualified fixed field from the existing integration study. Distinguish
the first-element normal displacement trace from physical crack aperture.
This diagnostic does not establish the effect on solved inlet pressure.
"""
from pathlib import Path
import json
import os
import numpy as np
from circular_kgd_fields import Fields
from verify_kgd_bracket_prefix import checked,sha


def main():
    os.sched_setaffinity(0,{12})
    E=Path('validation/evidence/reference-model')
    previous_path=E/'KGD-first-row-split-quadrature-r1.json'
    previous=checked(previous_path); assert previous['passed']
    f=Fields(previous['source_case'])
    deck=Path(f.receipt['command'][f.receipt['command'].index('-i')+1])
    assert '  [Quadrature]\n    order = FIFTH\n' in deck.read_text()
    cells=np.asarray(previous['selected_cells'],int)
    name='KGD-first-row-production-rule-coverage-r1'
    output=E/(name+'.json'); plan=E/(name+'-plan.json')
    assert not output.exists() and not plan.exists()
    paths=[Path(__file__),previous_path,f.receipt_path,f.exodus,deck]
    plan.write_text(json.dumps(dict(scope=__doc__,source_fields_unchanged=True,
        points_per_axis=[3,5,12],hypotheses=[
            'The production three-point normal sites miss compression in the first row.',
            'They already sample that compression; the sensitivity instead reflects its weight.'
        ],definition='Normal compression means F_yy<1 in this aligned geometry.',
        physical_aperture_claimed=False,new_nonlinear_solves=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    rows=[]
    for count in [3,5,12]:
        q,w=np.polynomial.legendre.leggauss(count)
        xi,eta=np.meshgrid(q,q)
        elements=np.repeat(cells,count*count)
        state=f.state(-1,elements,np.tile(xi.ravel(),len(cells)),
            np.tile(eta.ravel(),len(cells)))
        normal=state['F'][:,1,1].reshape(len(cells),-1)
        weight=np.tile(np.outer(w,w).ravel(),len(cells))*state['reference_det']
        rows.append(dict(points_per_axis=count,maximum_normal_reference_coordinate_fraction=float((q[-1]+1)/2),
            selected_cells=len(cells),minimum_normal_stretch=float(normal.min()),
            normal_compression_sample_count=int((normal<1).sum()),
            cells_with_sampled_normal_compression=int(np.any(normal<1,axis=1).sum()),
            sampled_compressed_reference_area=float(np.sum(weight*(normal.ravel()<1))),
            first_cell_minimum_normal_stretch=float(normal[0].min()),
            first_cell_compression_sample_count=int((normal[0]<1).sum())))
    trace=previous['first_cell_symmetry_trace']
    zero=trace['zero_normal_displacement_gradient_at_fraction']
    u=f.u[-1,cells[0],:,1]
    first_rows=[]
    for count in [3,5,12]:
        q,_=np.polynomial.legendre.leggauss(count)
        # The old trace is the x=0 edge of the first symmetry element.
        s=f.state(-1,np.repeat(cells[0],count),-1.,q)
        first_rows.append(dict(points_per_axis=count,
            normal_stretches=s['F'][:,1,1].tolist(),
            any_normal_compression_sampled=bool(np.any(s['F'][:,1,1]<1))))
    result=dict(scope=__doc__,passed=True,source_case=previous['source_case'],
        production_quadrature_order='FIFTH',production_points_per_axis=3,
        aligned_normal_direction='reference/current y; F_yy is measured directly',
        first_element_symmetry_edge_gradient_zero_fraction=zero,
        first_element_trace_is_not_physical_aperture=True,
        production_last_normal_site_precedes_trace_gradient_zero=bool(rows[0]['maximum_normal_reference_coordinate_fraction']<zero),
        records=rows,first_element_edge_records=first_rows,
        coupled_pressure_effect_verified=False,full_quadrature_convergence_verified=False,
        bindings={str(p):sha(p) for p in [*paths,plan]})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,json.dumps(rows),flush=True)


if __name__=='__main__':
    main()
