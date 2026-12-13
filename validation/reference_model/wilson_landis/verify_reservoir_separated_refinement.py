"""Bind the separated diffuse-consolidation comparisons to matched inputs."""
from pathlib import Path
import hashlib
import json
import numpy as np


def main():
    root = Path('validation/evidence/reference-model')
    names = ['explicit-grain-WL-reservoir-' + value + '-r1' for value in
             ['n800-t160', 'n800-t320', 'n1600-t320']]
    runs, bindings = [], {}
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for name in names:
        source = root / (name + '.json')
        audit = root / (name + '-mass-reservoir.json')
        run, gate = [json.loads(path.read_text()) for path in [source, audit]]
        assert run['exit_code'] == 0 and run['library_unchanged']
        assert run['all_ranks_library_verified'] and gate['passed']
        assert run['library_sha256'] == 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
        for record in [run, gate]:
            for path, digest in record.get('bindings', record.get('sha256', {})).items():
                assert sha(path) == digest, path
        bindings.update({str(path): sha(path) for path in [source, audit]})
        runs.append(run)
    parameters = [run['parameters'] for run in runs]
    changes = []
    allowed = [{'name', 'steps'}, {'name', 'cells', 'reservoir_cells',
               'reference_mesh_width', 'initial_profile',
               'initial_diffuse_surface_displacement',
               'maximum_local_initial_equilibrium_defect'}]
    for first, second, expected in zip(parameters[:-1], parameters[1:], allowed):
        changed = {key for key in first.keys() | second.keys()
                   if first.get(key) != second.get(key)}
        assert changed == expected, changed
        changes.append(sorted(changed))
    assert [row['time'] for row in runs[1]['history']] == [row['time'] for row in runs[2]['history']]
    first, second = [row['initial_profile'] for row in parameters[1:]]
    initial_differences = {key: float(np.max(abs(np.array(first[key]) -
        np.interp(first['x'], second['x'], second[key]))))
        for key in ['displacement', 'pressure']}
    plot = root / 'explicit-grain-WL-figure04-diffuse-labeled-r2.json'
    comparison = json.loads(plot.read_text())
    for path, digest in comparison['source_sha256'].items():
        assert sha(path) == digest, path
    assert len(comparison['matched_pair_differences']) == 2
    bindings[str(plot)] = sha(plot)
    output = root / 'explicit-grain-WL-reservoir-separated-refinement-check-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, matched_parameter_changes=changes,
        spatial_pair_time_sequence_identical=True,
        interpolated_initial_profile_spatial_differences=initial_differences,
        comparisons=comparison['matched_pair_differences'], bindings=bindings,
        driver_sha256=sha(__file__), passed=True,
        temporal_extrapolation_established=False,
        exact_published_recovery_established=False), indent=2) + '\n')
    print(json.dumps(dict(changes=changes, initial_differences=initial_differences,
                          comparisons=comparison['matched_pair_differences']), indent=2))


if __name__ == '__main__':
    main()
