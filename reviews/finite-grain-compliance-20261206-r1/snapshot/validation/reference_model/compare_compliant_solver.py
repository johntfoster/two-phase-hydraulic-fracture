"""Matched-settings pressure and solver observations for item10 crack controls.

This reports execution and pressure differences. Separate phase/work and
admissibility audits must pass before accepting a coupled physical result.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import numpy as np
from netCDF4 import Dataset, chartostring
from transverse_mesh import reference_shapes


def observe(case):
    path = Path('validation/evidence/reference-model')/(case+'.json')
    run = json.loads(path.read_text()); p = run['parameters']
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    sha = lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
    for f, digest in run['bindings'].items(): assert sha(f)==digest, f
    deck = Path('.agent-runtime/reference-model')/case/'flow.i'
    prep = Path('.agent-runtime/reference-model')/case/'prepare.i'
    text = deck.read_text()
    expected = 1/p['material']['K_s'] if p['grain_compliance_choice']=='physical' else 0.
    assert p['beta_s']==p['material']['beta_s']==expected
    def normalize(contents):
        contents = re.sub(r'(?m)^    beta_s = .*$', '    beta_s = COMPLIANCE', contents)
        field = (Path('build/reference-model')/(p['prepared_from']+'.e')).resolve()
        return contents.replace(str(field), 'INDEPENDENT_PREPARED_EQUILIBRIUM.e')
    meshpath = Path('build/reference-model')/(case+'.e')
    with Dataset(meshpath) as f:
        conn = np.asarray(f['connect1'][:], dtype=int)-1
        names = list(chartostring(np.ma.filled(f['name_nod_var'][:], b'\x00')))
        enames = list(chartostring(np.ma.filled(f['name_elem_var'][:], b'\x00')))
        pw = np.asarray(f[f'vals_nod_var{names.index("pw")+1}'][:])[:, conn[:, :4]]
        pc = np.asarray(f[f'vals_elem_var{enames.index("pressure_cell")+1}eb1'][:])
        times = np.asarray(f['time_whole'][:])
        X = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])[conn]
    assert times[-1]==p['end']
    nodes, weights = np.polynomial.legendre.leggauss({'FIFTH':3, 'SEVENTH':4, 'NINTH':5}[p['quadrature_order']])
    source_shape = np.zeros((len(conn), 4)); volumes = np.zeros(len(conn)); radius = p['well_half_width']
    assert radius > 0
    for e in range(len(conn)):
        for x, wx in zip(nodes, weights):
            for y, wy in zip(nodes, weights):
                N, G, P, B, det = reference_shapes(X[e], x, y)
                pos = N@X[e]; z = (pos-3)/radius
                kernel = np.prod(15/(16*radius)*(1-z*z)**2) if np.max(abs(z))<1 else 0.
                source_shape[e] += wx*wy*det*kernel*P
                volumes[e] += wx*wy*det
    source_weights = source_shape.sum(axis=1)
    assert abs(source_weights.sum()-1)<2e-13
    logpath = Path('.agent-runtime/reference-model')/case/(case+'.log')
    message = re.sub(r'\x1b\[[0-9;]*m', '', logpath.read_text())
    monitor = [s.strip() for s in message.splitlines() if 'Line search:' in s]
    full_steps_only = bool(monitor) and all('Line search: Using full step:' in s for s in monitor)
    history = []
    for k, t in enumerate(times):
        total = pw[k]+pc[k, :, None]
        row = next(row for row in run['history'] if abs(float(row['time'])-t)<1e-13)
        history.append(dict(time=float(t), minimum_pressure=float(total.min()), maximum_pressure=float(total.max()),
                            mean_pressure=float(volumes@total.mean(axis=1)/volumes.sum()),
                            source_weighted_pressure=float(np.sum(source_shape*pw[k])+source_weights@pc[k]),
                            nonlinear_iterations=int(float(row['nonlinear_iterations'])),
                            linear_iterations=int(float(row['linear_iterations']))))
    return dict(case=case, beta_s=p['beta_s'], grain_compliance_choice=p['grain_compliance_choice'],
                pressure_units='nondimensional, multiply by '+str(p['unit_scales_SI']['pressure'])+' Pa',
                history=history, line_search_monitor=monitor,
                line_search_rejected_trials=0 if full_steps_only else None,
                explicit_cubic_trial_rejection_events=sum('Cubic step no good, shrinking lambda' in s for s in monitor),
                quadratic_fit_events=sum('gnorm after quadratic fit' in s for s in monitor),
                line_search_count_scope='zero established only when every monitor line reports an accepted full step; otherwise raw monitor retained',
                timestep_attempt_lines=re.findall(r'Time Step \d+, time = .*', message),
                failure_lines=[s.strip() for s in message.splitlines() if re.search(r'\b(failed|failure|cutback|reject(?:ed|ion)?)\b|did not converge', s, re.I)],
                accepted_timestep_sizes=np.diff(times).tolist(), normalized_flow=normalize(text),
                normalized_preparation=normalize(prep.read_text()),
                bindings={str(f):sha(f) for f in [path, deck, prep, meshpath, logpath]})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--zero', required=True); p.add_argument('--physical', required=True); p.add_argument('--name', required=True)
    a = p.parse_args(); out = Path('validation/evidence/reference-model')/(a.name+'.json'); assert not out.exists()
    zero, physical = observe(a.zero), observe(a.physical)
    assert zero['grain_compliance_choice']=='zero' and physical['grain_compliance_choice']=='physical'
    assert zero.pop('normalized_flow')==physical.pop('normalized_flow'), 'Unmatched coupled inputs beyond compliance/prepared equilibrium.'
    assert zero.pop('normalized_preparation')==physical.pop('normalized_preparation'), 'Unmatched preparation inputs beyond compliance.'
    assert [s['time'] for s in zero['history']]==[s['time'] for s in physical['history']]
    difference = [dict(time=z['time'], source_pressure_change=p['source_weighted_pressure']-z['source_weighted_pressure'],
                       nonlinear_iteration_change=p['nonlinear_iterations']-z['nonlinear_iterations'],
                       linear_iteration_change=p['linear_iterations']-z['linear_iterations'])
                  for z, p in zip(zero['history'], physical['history'])]
    out.write_text(json.dumps(dict(scope=__doc__, matched_settings=True, records=[zero, physical], physical_minus_zero=difference,
                                   mass_work_admissibility_or_opening_resolution_verified=False,
                                   bindings={str(Path(__file__)):hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}), indent=2)+'\n')
    print(out, difference, flush=True)


if __name__=='__main__':
    main()
