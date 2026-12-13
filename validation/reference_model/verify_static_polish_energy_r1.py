"""Check stored-energy descent when removing the numerical damage term."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--numerical-audit',required=True)
    parser.add_argument('--polished',required=True)
    parser.add_argument('--equilibrium',required=True)
    parser.add_argument('--domain',required=True)
    parser.add_argument('--name',required=True);args=parser.parse_args()
    E=Path('validation/evidence/reference-model')
    paths=[Path(__file__),*[E/(n+'.json') for n in [args.numerical_audit,args.polished,args.equilibrium,args.domain]]]
    audit,run,equilibrium,domain=[checked(p) for p in paths[1:]]
    assert audit['passed'] and equilibrium['passed'] and domain['passed']
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert run['parameters']['numerical_proximal_term_removed']
    assert equilibrium['case']==domain['case']==args.polished
    previous=audit['steps'][-1]['independent_state']['energy']
    current=equilibrium['energy'];allowance=1e-12
    passed=bool(current<=previous+allowance)
    output=E/(args.name+'.json');assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=passed,
        numerical_case=audit['case'],polished_case=args.polished,
        previous_stored_energy=previous,polished_stored_energy=current,
        signed_energy_change=current-previous,absolute_allowance=allowance,
        allowance_inherited_from_numerical_energy_audit=True,
        original_force_damage_and_domain_gates_passed=True,
        uniqueness_or_full_stability_proven=False,physical_opening_verified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output,passed,current-previous,flush=True)
    assert passed,'Preserve a failed original-static energy transition.'


if __name__=='__main__':main()
