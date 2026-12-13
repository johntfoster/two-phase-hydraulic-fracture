"""Compiled zero-exterior-B endpoint of the scalar boundary pressure coupling.

Only the exterior verification datum B is zero. The interior finite solid
material remains unchanged; this is not a zero-porosity or grain-law limit.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import numpy as np
from netCDF4 import Dataset
import pressurized_explicit_grain
from verify_circular_scalar_pressure_control import replace_section
from verify_explicit_circular_native_history import fields
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    results, paths = [], [Path(__file__)]
    for mode in ['new-function', 'new-scalar']:
        old_case = 'circular-scalar-pressure-compiled-controls-r2-'+mode
        source = E/(old_case+'.json')
        old = json.loads(source.read_text())
        assert old['exit_code'] == 0 and old['all_ranks_library_verified']
        for path, digest in old['bindings'].items():
            assert sha(path) == digest, path
        original = Path(old['command'][old['command'].index('-i')+1])
        text = original.read_text()
        def exterior(s):
            s, count = re.subn(r'^    biot_coefficient = .*$', '    biot_coefficient = 0', s, flags=re.M)
            assert count == 1
            return s
        text = replace_section(text, 'UserObjects', exterior)
        material = r'^\[Materials\]\n.*?^\[\]\n'
        assert re.search(material, text, re.M | re.S)[0] == re.search(material, original.read_text(), re.M | re.S)[0]
        case = args.name+'-'+mode
        runtime = Path('.agent-runtime/reference-model')/case
        runtime.mkdir(exist_ok=False)
        deck = runtime/'solid.i'
        deck.write_text(text)
        mesh = Path(re.search(r'^    file = (.*)$', text, re.M)[1])
        parameters = copy.deepcopy(old['parameters'])
        parameters.update(name=case, exterior_B=0., interior_material_unchanged=True,
                          reference_mesh_runtime_path=str(mesh),
                          mpi_entrypoint_source=str(Path(__file__).resolve()))
        # The small patch is defined by the captured mesh, not template spacing.
        parameters['template_spacing'] = parameters.pop('spacing')
        manifest = runtime/'zero-exterior-B-manifest.json'
        parameters['physical_case_manifest'] = str(manifest)
        manifest.write_text(json.dumps(dict(scope=__doc__, parameters=parameters,
            bindings={str(p): sha(p) for p in [Path(__file__), source, original, deck, mesh]}), indent=2)+'\n')
        mpi_case_runner.RANKS = 1
        base = Path('build/reference-model/wilson-landis')/case
        mpi_case_runner.run(parameters['app'], deck, base, runtime, case, parameters)
        result = fields(base.with_suffix('.e'))
        results.append(result)
        paths += [source, E/(case+'.json'), base.with_suffix('.e')]
        if mode == 'new-scalar':
            log = runtime/(case+'.log')
            errors = list(map(float, re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log.read_text(errors='replace'))))
            assert errors and max(errors) < 1e-6
            paths.append(log)
    xa, ca, na, ga, _ = results[0]
    xb, cb, nb, gb, _ = results[1]
    np.testing.assert_array_equal(xa, xb)
    np.testing.assert_array_equal(ca, cb)
    difference = max([float(np.max(abs(na[n][-1]-nb[n][-1]))) for n in na]
                     +[float(abs(ga[n][-1]-gb[n][-1])) for n in ga])
    assert difference < 5e-11
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, exterior_B=0.,
        interior_material_unchanged=True, maximum_field_and_modal_difference=difference,
        jacobian_relative_errors=errors, actual_elements=len(ca), actual_nodes=len(xa),
        field_gate=5e-11, jacobian_gate=1e-6,
        bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(output, difference, errors, flush=True)


if __name__ == '__main__':
    main()
