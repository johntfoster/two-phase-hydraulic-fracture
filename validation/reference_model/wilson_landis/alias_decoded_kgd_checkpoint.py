"""Copy an exactly decoded input checkpoint without claiming it was regenerated."""
from pathlib import Path
import argparse
import json
import shutil

from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--replay', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source = evidence/(args.case+'.json')
    replay_path = evidence/(args.replay+'.json')
    run, replay = checked(source), checked(replay_path)
    assert run['exit_code'] == 0 and run['zero_new_advances_and_all_saved_variables_identical']
    assert replay['case'] == args.case and replay['exact_native_replay_verified']
    checkpoint = Path(run['command'][run['command'].index('--recover')+1])
    groups = list(checkpoint.parent.glob(checkpoint.name+'-*'))
    assert len(groups) == 1+run['parameters']['mpi_ranks']
    bound = {Path(path).resolve(): digest for path, digest in run['bindings'].items()}
    target = Path('build/reference-model/wilson-landis')/(args.case+'_cp')
    target.mkdir(exist_ok=False)
    files = {}
    for group in groups:
        shutil.copytree(group, target/group.name)
        for path in group.rglob('*'):
            if path.is_file():
                assert sha(path) == bound[path.resolve()]
                copy = target/group.name/path.relative_to(group)
                assert sha(copy) == sha(path)
                files[str(copy)] = sha(copy)
    field = Path('build/reference-model/wilson-landis')/(args.case+'.e')
    with Dataset(field) as data:
        time = float(data['time_whole'][-1])
    assert time == run['parameters']['end']
    result = dict(scope=__doc__, passed=True, case=args.case, qualified_time=time,
        native_solution_fields_masks_and_scalar_unknowns_exact=True,
        qualified_checkpoint_base=str((target/checkpoint.name).resolve()),
        checkpoint_copies_exactly_match_decoded_input=True, checkpoint_generated_by_closure=False,
        physical_history_audits_passed=False,
        bindings={str(path): sha(path) for path in [Path(__file__), source, replay_path, field, *map(Path, files)]})
    output = evidence/(args.case+'-native-field-gate-r1.json')
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
