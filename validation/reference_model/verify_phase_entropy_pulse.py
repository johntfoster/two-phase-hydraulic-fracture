"""Check smooth saturation refinement and density weighting of both EG entropy fluxes."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np

from check_core_flood_penalty import check
from core_flood import TOTAL_FLUX, INLET_SATURATION, fractional_flow
from core_flood_penalty_input import penalty_deck
from verify_core_flood import read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--app', type=Path, required=True)
    args = parser.parse_args()
    app = args.app.resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    runtime = Path('.agent-runtime/reference-model') / args.name
    receipt = Path('validation/evidence/reference-model') / (args.name+'.json')
    assert not receipt.exists()
    runtime.mkdir(exist_ok=False)
    cases = [(16, (1., 1.)), (32, (1., 1.)), (64, (1., 1.)), (32, (.75, 1.25))]
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    library_hash = sha(library)

    def execute(case):
        cells, densities = case
        label = f'{args.name}-{cells}-' + ('equal' if densities[0]==densities[1] else 'unequal')
        base = Path('build/reference-model') / label
        path = runtime / (label+'.i')
        log = runtime / (label+'.log')
        assert not base.with_suffix('.e').exists()
        text = penalty_deck(cells, 4, 'pulse')
        path.write_text(text)
        cmd = [str(app), '-i', str(path), '--n-threads=1', 'Outputs/file_base='+str(base)]
        if densities[0] != densities[1]:
            inlet = TOTAL_FLUX * fractional_flow(INLET_SATURATION)
            cmd.extend([f'Materials/active_energy/reference_density=2 {densities[0]} {densities[1]}',
                        f'Functions/inlet_g/value={densities[0]*inlet}',
                        f'Functions/inlet_w/value={densities[1]*(TOTAL_FLUX-inlet)}'])
        with log.open('w') as stream:
            subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, check=True)
        return base, cmd, [path,log,base.with_suffix('.e'),base.with_suffix('.csv')]

    with ThreadPoolExecutor(max_workers=2) as pool:
        outputs = list(pool.map(execute, cases))
    results = []
    for (cells, densities), (base, command, files) in zip(cases, outputs):
        result = check(base, 'pulse', 4, densities)
        assert 'shared_maximum' in result['sensor']
        result.update(densities=densities, command=command, bindings={str(p):sha(p) for p in files})
        results.append(result)
    # With constant densities the mass balances can each be divided by density.
    # Matching both fields tests the nonzero total-row term independently of the ledgers.
    t, edges, equal, _ = read(outputs[1][0])
    t2, edges2, unequal, _ = read(outputs[3][0])
    np.testing.assert_allclose(t, t2, atol=1e-12, rtol=0)
    np.testing.assert_array_equal(edges, edges2)
    field_errors = {key:float(np.max(abs(equal[key]-unequal[key]))) for key in ['S','P','qg','qw','nu']}
    assert max(field_errors.values()) < 1e-7, field_errors
    assert results[1]['peak_total_artificial_mass_flux'] == 0
    assert results[3]['peak_total_artificial_mass_flux'] > 1e-7
    rates = np.log2(np.array([r['L2'] for r in results[:2]])/np.array([r['L2'] for r in results[1:3]]))
    assert rates.min() > 1.8, rates
    assert sha(library) == library_hash
    sources = [Path(__file__), *(Path(__file__).with_name(n+'.py') for n in
        ['core_flood_penalty_input','verify_explicit_grain_core_flood','core_flood','phase_entropy','check_core_flood_penalty','verify_core_flood','buckley_leverett'])]
    receipt.write_text(json.dumps(dict(passed=True,scope=__doc__,cases=results,smooth_L2_orders=rates.tolist(),
        density_rescaling_max_difference=field_errors, library_sha256=library_hash,
        bindings={str(p):sha(p) for p in [*sources,app,library]}),indent=2)+'\n')
    print(receipt, rates, field_errors)


if __name__ == '__main__':
    main()
