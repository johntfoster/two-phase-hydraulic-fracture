"""Experimental pressure-work evaluation for closed intrinsic-velocity cracks.

Use only after compiled operator and Jacobian qualification. Fresh preparation
and loading must use the same library. Continuous weak pressure work is
unchanged; its finite-quadrature evaluation needs separate field/work checks.
"""
import copy
import hashlib
from pathlib import Path

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_scalar_last_compliant_fracture as entry


def words(value):
    return str(value).strip("'\"").split()


def adapt(parts):
    """Replace only pressure momentum work in the qualified closed-box recipe."""
    if 'pw' not in parts['Variables']:
        return parts
    active=parts['Materials']['active']
    assert active['type']=='ADReferenceDamageEnergy'
    assert float(active['capillary_curvature'])>=0
    assert active.get('compute_fraction_gradients','true') in ('true',True)
    flows={name:value for name,value in parts['Materials'].items()
           if value.get('type')=='ADFractureFluidBalance'}
    assert {v['phase'] for v in flows.values()} in ({'w'},{'g','w'})
    all_velocities={v for flow in flows.values() for v in words(flow['velocity'])}
    for v in all_velocities:
        walls=[bc for bc in parts['BCs'].values() if bc.get('variable')==v and
               bc.get('type')=='DirichletBC' and float(bc.get('value',1))==0]
        assert len(walls)==1 and set(words(walls[0]['boundary']))=={'left','right','top','bottom'},v
        assert parts['Variables'][v]['order']=='SECOND'
    # Reject remaining consumers before disabling expensive fraction gradients.
    for name,value in parts['Materials'].items():
        if name not in flows:
            assert not any('fraction_gradient' in str(v) for v in value.values()),name
    for name,value in flows.items():
        phase=value['phase']; full='gas' if phase=='g' else 'water'
        assert value.get('relative_volume_flux_form','false') in ('false',False)
        assert value.get('brinkman_shear','intrinsic_newtonian')=='intrinsic_newtonian'
        assert value['fraction_property']=='fracture_'+full+'_fraction'
        assert value['pressure_property']=='fracture_pressure_'+phase
        assert value.pop('fraction_gradient_property')=='fracture_'+full+'_fraction_gradient'
        gradient='intrinsic_pressure_gradient_'+phase
        value['pressure_gradient_property']=gradient
        helper=dict(type='ADFracturePhasePressureGradient',phase=phase,
            property_name=gradient, capillary_curvature=active['capillary_curvature'])
        for coupling in ('pressure_w','pressure_enrichment','gas_saturation','saturation_enrichment'):
            if coupling in active:helper[coupling]=active[coupling]
        assert gradient not in parts['Materials']
        parts['Materials'][gradient]=helper
        enrichment='eg_pressure_enrichment_'+phase
        assert parts['Materials'][enrichment]['property_name']==enrichment
        for i,v in enumerate(words(value['velocity'])):
            found=[face for face in parts['DGKernels'].values() if
                   face.get('type')=='ADFracturePressureFractionFace' and face.get('variable')==v]
            assert len(found)==1,(v,found)
            face=found[0]
            assert int(face['component'])==i and face['fraction']==value['fraction_property']
            assert face['pressure']==value['pressure_property']
            face.update(type='ADFracturePressureJumpFace',pressure=enrichment)
            key='intrinsic_pressure_exterior_'+v
            assert key not in parts['BCs']
            parts['BCs'][key]=dict(type='ADFracturePressureExteriorWork',variable=v,
                component=i,pressure=value['pressure_property'],fraction=value['fraction_property'],
                boundary="'left right top bottom'")
    active['compute_fraction_gradients']='false'
    assert not any(v.get('type')=='ADFracturePressureFractionFace' for v in parts['DGKernels'].values())
    return parts


def main():
    old_render,old_run=workflow.render,mpi_case_runner.run
    def render(parts,tail):
        return old_render(adapt(copy.deepcopy(parts)),tail)
    def run(app,deck,base,runtime,name,parameters):
        source=Path(__file__).resolve()
        note=Path('references/notes/intrinsic-pressure-work-by-parts.md')
        params=dict(parameters,intrinsic_pressure_work_evaluation='reference pressure gradient, interior pressure jump, exterior pressure work',
            intrinsic_pressure_work_equations=['eq:ct-tractions','eq:ct-flow-reference-weak','eq:active-velocity-pressure-face'],
            pressure_work_derivation=str(note),pressure_work_derivation_sha256=hashlib.sha256(note.read_bytes()).hexdigest(),
            pressure_work_scope='closed square; intrinsic velocities and intrinsic Newtonian shear',
            finite_quadrature_pressure_evaluation_changed=parameters['stage']=='coupled_loading',
            previous_pressure_work_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            pressure_work_production_adopted=False)
        return old_run(app,deck,base,runtime,name,params)
    workflow.render,mpi_case_runner.run=render,run
    entry.main()


if __name__=='__main__':
    main()
