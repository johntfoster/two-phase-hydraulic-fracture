"""Bind the zero-compliance mineral-volume oracle to a current mechanical run.

The scalar oracle's unused second-solid data are zero. Its retained mineral
equation is precisely the explicit beta_s=0 specialization. This checks saved
spatial samples; it does not verify equilibrium or a fluid mass balance.
"""
from pathlib import Path
import argparse
import hashlib
import json
import diagnose_pressurized_admissibility as oracle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    out = evidence/(args.name+'.json')
    assert not out.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    receipt = evidence/(args.case+'.json')
    run = json.loads(receipt.read_text())
    p = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert p['material_interface'] == 'one_solid_s_g_w'
    assert p['grain_compliance_choice'] == 'explicit_zero' and p['beta_s'] == 0
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    manifest = Path(p['physical_case_manifest'])
    for path, digest in json.loads(manifest.read_text())['bindings'].items():
        assert sha(path) == digest, path
    check = oracle.diagnose(args.case)
    assert check['all_saved_accepted_states_included']
    source = evidence/(args.case+'-mechanical-admissibility-all-states.json')
    paths = [Path(__file__), receipt, manifest, source]
    passed = check['sampled_pore_admissibility_passed']
    result = dict(passed=passed, case=args.case, scope=__doc__,
                  beta_s=0, all_saved_states_included=True,
                  minimum_sampled_pore_fraction=check['minimum_sampled_pore_fraction'],
                  maximum_independent_root_difference=check['maximum_Brent_root_difference'],
                  full_figure5_recovery_verified=False,
                  equilibrium_or_flow_ledger_verified=False,
                  bindings={str(path): sha(path) for path in paths})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out)
    assert passed, 'Preserve failed sampled-domain evidence.'


if __name__ == '__main__':
    main()
