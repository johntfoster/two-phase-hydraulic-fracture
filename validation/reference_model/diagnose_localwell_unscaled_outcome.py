"""Record the bounded residual-metric test without qualifying an unsolved state.

Require a terminal owner receipt and exact one-factor input identity. Compare
reported residual histories with the original damped preparation. A converged
application still requires its own independent equilibrium and domain audits.
"""
from pathlib import Path
import json, re
from wilson_landis.verify_kgd_bracket_prefix import checked, sha


def main():
    E=Path('validation/evidence/reference-model')
    name='localwell-normal658-unscaled-preparation-r1'
    output=E/(name+'-outcome-r1.json')
    assert not output.exists()
    owner_path=E/(name+'-owner-execution.json')
    owner=checked(owner_path)
    run_path=E/(name+'-prepare.json'); run=checked(run_path)
    original_path=E/'localwell-normal-level658-preparation-r1-prepare.json'
    original=checked(original_path)
    def files(receipt):
        deck=Path(receipt['command'][receipt['command'].index('-i')+1])
        base=next(v.split('=',1)[1] for v in receipt['command'] if v.startswith('Outputs/file_base='))
        log=deck.parent/(Path(base).name+'.log')
        return deck, log
    deck,log=files(run); source_deck,source_log=files(original)
    before=source_deck.read_text(); after=deck.read_text()
    assert after.replace('  automatic_scaling = false','  automatic_scaling = true')==before
    assert run['all_ranks_library_verified'] and run['library_sha256']==original['library_sha256']
    assert run['parameters']['beta_s']==1/run['parameters']['material']['K_s']
    def norms(path):
        text=re.sub(r'\x1b\[[0-9;]*m','',path.read_text())
        return [dict(iteration=int(i),norm=float(v)) for i,v in re.findall(r'(?<!\d)(\d+) Nonlinear \|R\| = (\S+)',text)]
    actual,reference=norms(log),norms(source_log)
    assert len(actual)>=3
    qualified=False; audits=[]
    if run['exit_code']==0:
        assert owner['passed']
        for suffix in ['equilibrium-r1','domain-r1']:
            path=E/(name+'-'+suffix+'.json'); audit=checked(path)
            assert audit['passed']; audits.append(path)
        qualified=True
    else:
        assert not owner['passed']
    paths=[Path(__file__),owner_path,run_path,original_path,deck,log,source_deck,source_log,*audits]
    result=dict(diagnosis_completed=True,sole_input_change='automatic_scaling true to false',
        application_exit_code=run['exit_code'],owner_stop_reason=owner.get('resource_guard'),
        actual_residual_history=actual,original_backtracking_residual_history=reference,
        nonlinear_residual_metric_changed=True,
        absolute_residual_norms_not_compared_across_metrics=True,
        physical_material_initialization_bounds_and_tolerance_values_unchanged=True,
        independent_physical_acceptance_gates_unchanged=True,
        minimum_observed_residual=min(r['norm'] for r in actual),
        final_observed_residual=actual[-1]['norm'],
        own_static_equilibrium_and_domain_qualified=qualified,
        opening_or_propagation_verified=False,
        interpretation=('The unscaled comparison reaches the original independent static gates.' if qualified else
            'Disabling automatic residual scaling did not produce a qualified static state within the declared budget. '
            'This does not identify a unique cause or establish nonexistence of an equilibrium.'),
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output, qualified, result['final_observed_residual'])


if __name__=='__main__':main()
