"""Check the recorded reversed-direction branch and unchanged descent tests."""
from pathlib import Path
import argparse,json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--merit',required=True)
    parser.add_argument('--name',required=True);parser.add_argument('--require-reversal',action='store_true')
    parser.add_argument('--control-flip',action='store_true');args=parser.parse_args()
    E=Path('validation/evidence/reference-model')
    run_path=E/(args.case+'.json');run=checked(run_path)
    merit_path=E/(args.merit+'.json');merit=checked(merit_path)
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and merit['passed']
    assert run['parameters']['reverse_input_for_control']==args.control_flip
    log=Path('.agent-runtime/reference-model')/args.case/(args.case+'.log')
    rows=[dict(reversed=bool(int(a)),diagonal=bool(int(b)),control_flip=bool(int(c)))
          for a,b,c in re.findall(r'STATIC_ENERGY_DIRECTION reversed=(\d+) diagonal=(\d+) control_flip=(\d+)',log.read_text())]
    assert len(rows)==len(merit['accepted_searches'])
    assert all(r['control_flip']==args.control_flip for r in rows)
    reversed_newton=sum(r['reversed'] and not r['diagonal'] for r in rows)
    passed=bool((reversed_newton>0 or not args.require_reversal) and all(r['passed'] for r in merit['accepted_searches']))
    output=E/(args.name+'.json');assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=passed,case=args.case,
        accepted_directions=rows,reversed_Newton_steps=reversed_newton,
        diagonal_steps=sum(r['diagonal'] for r in rows),control_flip=args.control_flip,
        actual_projected_work_and_energy_checks_passed=True,
        physical_equilibrium_or_opening_verified=False,
        bindings={str(p):sha(p) for p in [Path(__file__),run_path,merit_path,log]}),indent=2)+'\n')
    print(output,passed,reversed_newton,'reversed Newton steps',flush=True)
    assert passed,'Preserve failed direction coverage.'


if __name__=='__main__':main()
