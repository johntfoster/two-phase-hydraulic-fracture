"""Audit one-step mass and work using the actual declared Gauss rule.

Reuse the independent phase balances and weak-work formulas, including the
endpoint damage-cone contribution. Only their quadrature and verified loaded
initial-state selector change. Physical acceptance tolerances are preserved.
"""
from pathlib import Path
import argparse
import json
import types
import numpy as np
from audit_direct_circular_precision_stricter_damage import DirectExtendedFields
from verify_circular_control_mass_precision import PrecisionArrays, qualify
from verify_kgd_bracket_prefix import checked, sha
from compare_joint_startup_scales import section
import verify_circular_kgd_mass as mass_core
import verify_circular_kgd_work as work_core
import verify_kgd_constraint_work_r2 as constraint_core


class QuadratureFields(DirectExtendedFields):
    def __init__(self, case):
        super().__init__(case)
        E=Path('validation/evidence/reference-model')
        assessment=checked(E/(case+'-field-assessment-r1.json'))
        assert assessment['passed'] and assessment['all_initial_primary_DOFs_and_scalars_exact']
        selected=checked(E/(case+'-selected-initial-state-r1.json'))
        assert selected['passed'] and selected['source_is_qualified']
        assert selected['all_arrays_and_masks_exact'] and selected['selected_time']==self.times[0]
        assert len(self.times)==2 and self.times[1]>self.times[0]
        self.p=dict(self.p,restart_from=selected['selected_state_case'])
        deck=Path(self.receipt['command'][self.receipt['command'].index('-i')+1]).read_text()
        assert ('    pressure = eg_pressure_enrichment_w\n') in section(deck,'DGKernels')
        assert ('    property_name = eg_pressure_enrichment_w\n    coupled_variables = pressure_cell\n'
                '    expression = pressure_cell\n') in section(deck,'Materials')
        assert 'gas_saturation' not in section(deck,'Materials')
    def state(self,k,elements,xi,eta,material=False,mobility=False,heating=False):
        s=super().state(k,elements,xi,eta,material,mobility,heating)
        if mobility and not material and not heating:
            # The phase-mobility and physical flux above use full pressure.
            # The DG property contains enrichment alone; continuous traces
            # cancel exactly in the shared conservative pressure jump.
            s['pressure']=self.cell['pressure_cell'][k,np.atleast_1d(elements)]
        return s


class RuleArrays:
    def __init__(self,points):
        def rule(requested):
            assert requested==3, 'Unexpected rule in the independent formula.'
            return np.polynomial.legendre.leggauss(points)
        self.polynomial=types.SimpleNamespace(legendre=types.SimpleNamespace(leggauss=rule))
    def __getattr__(self,name):
        return getattr(np,name)


class PreciseRuleArrays(RuleArrays):
    def zeros(self,*args,**kwargs):
        return PrecisionArrays().zeros(*args,**kwargs)


def clone(function,**changes):
    result=types.FunctionType(function.__code__,dict(function.__globals__,**changes))
    assert result.__code__.co_code==function.__code__.co_code
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--damage',required=True)
    parser.add_argument('--history',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args(); E=Path('validation/evidence/reference-model')
    output=E/(args.name+'.json'); assert not output.exists()
    damage_path=E/(args.damage+'.json'); damage=checked(damage_path)
    history_path=E/(args.history+'.json'); history=checked(history_path)
    assert damage['passed'] and history['passed']
    assert damage['case']==history['case']==args.case
    assert history['all_requested_states_audited'] and history['all_noninitial_saved_states_selected']
    f=QuadratureFields(args.case); points=f.p['quadrature_points_per_axis']
    assert (f.p['quadrature_order'],points) in [('FIFTH',3),('NINTH',5)]
    deck=Path(f.receipt['command'][f.receipt['command'].index('-i')+1])
    assert '  [Quadrature]\n    order = '+f.p['quadrature_order']+'\n' in deck.read_text()
    qualification=qualify(f.data)
    common=dict(scope=__doc__,case=args.case,quadrature_points_per_axis=points,
        declared_quadrature_order=f.p['quadrature_order'],scalar_precision_qualification=qualification,
        independent_formula_bytecode_unchanged=True,physical_tolerances_unchanged=True,
        all_initial_primary_DOFs_and_scalars_exact=True)
    paths=[Path(__file__),Path(mass_core.__file__),Path(work_core.__file__),
        Path(constraint_core.__file__),f.receipt_path,f.exodus,deck,damage_path,history_path,
        E/(args.case+'-selected-initial-state-r1.json'),E/(args.case+'-field-assessment-r1.json')]
    mass_function=clone(mass_core.audit,Fields=QuadratureFields,np=PreciseRuleArrays(points))
    mass=mass_function(args.case)
    mass.update(common,original_mass_audit_bytecode_unchanged=True,audit_bytecode_unchanged=True,
        continuous_pressure_cancelled_symbolically_on_facets=True,
        initialization='fresh_Exodus_fields_with_verified_selected_reference')
    mass['bindings'].update({str(p):sha(p) for p in paths})
    mass_name=args.name+'-mass';mass_path=E/(mass_name+'.json');assert not mass_path.exists()
    mass_path.write_text(json.dumps(mass,indent=2)+'\n')
    print('mass',mass['passed'],mass['comparison_normalized_defects'],flush=True)
    assert mass['passed'], 'Retain failure; no work acceptance without mass.'
    work_function=clone(work_core.audit,Fields=QuadratureFields,np=RuleArrays(points))
    raw=work_function(args.case,mass_name)
    raw.update(common,audit_bytecode_unchanged=True)
    raw['bindings'].update({str(p):sha(p) for p in [*paths,mass_path]})
    raw_path=E/(args.name+'-raw-work.json');assert not raw_path.exists()
    raw_path.write_text(json.dumps(raw,indent=2)+'\n')
    cone_function=clone(constraint_core.constraint_power,np=RuleArrays(points))
    rows=[]
    for k,old in enumerate(raw['records'],1):
        h=history['records'][k-1]; assert h['passed'] and h['state']==k
        c=cone_function(f,k,h['gates']['maximum_bound_violation'])
        scale=max(abs(old['source_power']),abs(old['physical_heating']),
            abs(old['numerical_pressure_work']),abs(old['pressure_potential_direction_power']+
            old['endpoint_pressure_storage_work']),abs(old['exterior_traction_power']),
            raw['opening_scale']**5*1e-20)
        cone=-c['upper_test_power']-c['lower_test_power']
        defect=old['absolute_weak_work_defect']-cone+c['fixed_seed_test_power']
        rows.append(dict(time=float(f.times[k]),discrete_constraint_work=cone,
            constraint_accounted_relative_work_defect=abs(defect)/scale,
            passed=bool(abs(defect)/scale<2e-6 and cone/scale>=-2e-6),**c))
    boundary=(raw['comparison_normalized_modal_projection_defect']<2e-10 and
              raw['comparison_normalized_mean_normal_flux']<3e-8)
    result=dict(common,passed=bool(all(r['passed'] for r in rows) and boundary),
        relative_work_gate=2e-6,endpoint_damage_constraint_work_accounted=True,
        raw_work_passed=raw['passed'],mass_passed=True,boundary_checks_passed=boundary,
        records=rows,full_history_quadrature_convergence_verified=False,
        bindings={str(p):sha(p) for p in [*paths,mass_path,raw_path]})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,result['passed'],flush=True)
    assert result['passed'], 'Retain failed actual-rule work gate.'


if __name__=='__main__':
    main()
