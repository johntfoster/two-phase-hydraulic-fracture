"""Freeze a live mechanical pressure reversal as an unaccepted diagnostic.

This observation cannot replace completed history, domain or equilibrium/work
gates. The opening-control displacement is not injected fluid volume.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import time


def witness(worker, expected):
    p = Path('/proc', str(worker['pid']))
    fields = p.joinpath('stat').read_text().rsplit(')',1)[1].split()
    assert int(fields[19]) == worker['birth_ticks']
    libraries = {line.split()[-1] for line in p.joinpath('maps').read_text().splitlines()
                 if 'libfour_phase_fracture-opt.so' in line}
    sha = lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert len(libraries) == 1 and sha(next(iter(libraries))) == expected
    return dict(pid=worker['pid'], birth_ticks=worker['birth_ticks'], library_sha256=expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--preparation', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    source = E/(args.preparation+'.json'); prep = json.loads(source.read_text())
    assert prep['exit_code'] == 0 and prep['all_ranks_library_verified']
    assert prep['parameters']['beta_s'] == 0
    sha = lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for p,h in prep['bindings'].items(): assert sha(p) == h, p
    state_path = Path('.agent-runtime/detached-launches')/(args.case+'-state.json')
    state = json.loads(state_path.read_text()); assert state.get('stage') != 'diagnostic_terminal'
    workers = state['worker_placements']; assert len(workers) == 1
    before = witness(workers[0], prep['library_sha256'])
    live = Path('build/reference-model/wilson-landis')/(args.case+'.csv')
    snapshot = live.with_name(args.name+'.csv'); assert not snapshot.exists()
    content = live.read_bytes(); digest = hashlib.sha256(content).hexdigest()
    snapshot.write_bytes(content)
    assert sha(live) == digest == sha(snapshot)
    assert witness(workers[0], prep['library_sha256']) == before
    rows = list(csv.DictReader(content.decode().splitlines()))
    times = [float(r['time']) for r in rows]
    assert len(rows) > 2 and all(b > a for a,b in zip(times,times[1:]))
    pressure = [float(r['pressure_load']) for r in rows]
    peak = max(range(len(rows)), key=pressure.__getitem__)
    interior = 0 < peak < len(rows)-1
    drop = (pressure[peak]-min(pressure[peak+1:]))/pressure[peak] if interior and pressure[peak] > 0 else 0.
    growth = float(rows[-1]['tip_phase'])-float(rows[0]['tip_phase'])
    deck = Path('.agent-runtime/reference-model')/args.case/'solid.i'
    paths = [Path(__file__), source, snapshot, deck]
    result = dict(scope=__doc__, case=args.case, recorded_unix=time.time(),
        accepted_output_rows=len(rows), captured_time_range=[times[0],times[-1]],
        maximum_sampled_pressure=pressure[peak], maximum_pressure_time=times[peak],
        maximum_pressure_row=peak, sampled_maximum_is_interior=interior,
        relative_post_maximum_drop=drop, fixed_probe_damage_growth=growth,
        sampled_pressure_reversal_with_damage_growth=interior and drop > 1e-4 and growth > .02,
        live_witness=before, source_CSV_sha256_at_capture=digest,
        equilibrium_history_domain_work_accepted=False,
        complete_figure5_recovery=False, mesh_or_quadrature_convergence_verified=False,
        fluid_transport_or_injected_volume_solved=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'unaccepted observed reversal', result['sampled_pressure_reversal_with_damage_growth'],
          pressure[peak], drop, flush=True)


if __name__ == '__main__':
    main()
