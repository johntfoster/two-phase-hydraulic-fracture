"""Compare two independently qualified static preparations on the same mesh.

Preserve every original physical gate. Report a strict field comparison
separately; neither field agreement nor a small energy difference proves
uniqueness of a nonconvex equilibrium.
"""
from pathlib import Path
import argparse
import json
import os
import sys
import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', nargs=2, required=True)
    parser.add_argument('--equilibria', nargs=2, required=True)
    parser.add_argument('--domains', nargs=2, required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    E = Path('validation/evidence/reference-model')
    paths, runs, fields, decks, equilibria = [Path(__file__)], [], [], [], []
    for case, eq, domain in zip(args.cases, args.equilibria, args.domains):
        rp, ep, dp = [E / (name + '.json') for name in [case, eq, domain]]
        run, equilibrium, admissibility = checked(rp), checked(ep), checked(dp)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert run['parameters']['stage'] == 'mechanical_preparation'
        assert equilibrium['passed'] and equilibrium['case'] == case
        assert admissibility['passed'] and admissibility['case'] == case
        field = Path('build/reference-model') / (case + '.e')
        deck = Path(run['command'][run['command'].index('-i') + 1])
        assert sha(field) == run['bindings'][str(field)]
        assert sha(deck) == run['input_sha256']
        assert 'rate_coefficient' not in section(deck.read_text(), 'Kernels')
        assert 'type = Steady' in section(deck.read_text(), 'Executioner')
        with Dataset(field) as f:
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            conn = np.asarray(f['connect1'][:], int) - 1
            names = list(chartostring(f['name_nod_var'][:]))
            values = {n: np.asarray(f['vals_nod_var' + str(names.index(n) + 1)][-1])
                      for n in ['ux', 'uy', 'd', 'pw', 'sg']}
        assert np.max(abs(values['pw'])) == np.max(abs(values['sg'])) == 0
        runs.append(run)
        fields.append((points, conn, values))
        decks.append(deck)
        equilibria.append(equilibrium)
        paths += [rp, ep, dp, field, deck]
    assert runs[0]['parameters']['material'] == runs[1]['parameters']['material']
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    for title in ['Problem', 'Mesh', 'Variables', 'AuxVariables', 'Materials',
                  'Kernels', 'BCs', 'Bounds']:
        assert section(decks[0].read_text(), title) == section(decks[1].read_text(), title), title
    xp, xc, xv = fields[0]
    yp, yc, yv = fields[1]
    assert len(xp) == len(yp) and len(xc) == len(yc)
    lookup = {tuple(point): i for i, point in enumerate(yp)}
    assert len(lookup) == len(yp)
    mapping = np.array([lookup[tuple(point)] for point in xp], int)
    assert len(np.unique(mapping)) == len(xp)
    np.testing.assert_array_equal(xp, yp[mapping])
    assert set(map(tuple, mapping[xc])) == set(map(tuple, yc))
    vertices = np.unique(xc[:, :4])
    errors = {n: float(np.max(abs(xv[n] - yv[n][mapping]))) for n in ['ux', 'uy']}
    errors['d'] = float(np.max(abs(xv['d'][vertices] - yv['d'][mapping[vertices]])))
    gate = 5e-11
    energies = [float(eq['energy']) for eq in equilibria]
    output = E / (args.name + '.json')
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, comparison_completed=True,
        cases=args.cases, all_original_equilibrium_and_domain_gates_passed=True,
        physical_input_sections_identical=True, original_static_rows_restored=True,
        same_loaded_library=True, exact_coordinate_mapping=True, interpolated_fields=False,
        maximum_independent_field_differences=errors, strict_field_identity_gate=gate,
        strict_field_identity_passed=max(errors.values()) < gate,
        maximum_interpolated_damage_difference=float(np.max(abs(xv['d'] - yv['d'][mapping]))),
        independent_energies=energies, relative_energy_difference=energies[0]/energies[1]-1,
        unique_equilibrium_proven=False, physical_opening_gate9_qualified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, errors, 'energy difference', energies[0]/energies[1]-1, flush=True)


if __name__ == '__main__':
    main()
