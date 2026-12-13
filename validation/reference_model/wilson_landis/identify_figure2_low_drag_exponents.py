"""Test lower positive drag exponents in a conditional Figure2 reconstruction.

This reconstructs unspecified benchmark parameters. The open profile is a
holdout. No fitted parameter enters the physical flow model or KGD inputs.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from scipy.optimize import minimize_scalar
import identify_fixed_strip_cutoff as coordinates
from reference_strip_drag_exponent import reference
from verify_explicit_grain_fixed_strip import reference as qualified_reference


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json'); assert not out.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    gate = E/'explicit-grain-WL-fixed-strip-independent-operator-r1.json'
    check = json.loads(gate.read_text()); assert check['passed']
    for path, digest in check['bindings'].items(): assert sha(path) == digest, path
    paths = [Path(__file__), gate, Path(coordinates.__file__),
             Path(__file__).with_name('reference_strip_drag_exponent.py'),
             Path(__file__).with_name('verify_explicit_grain_fixed_strip.py')]
    replay_cases = 0
    for h in [.5, .25, .125]:
        for aperture in [0., .01, 2.]:
            for scaled in [False, True]:
                row = dict(h=h, opening=aperture, scaled=scaled,
                           permeability=.001, critical_stretch=1.002)
                before, after = qualified_reference(row), reference(row)
                np.testing.assert_array_equal(before['q'], after['q'])
                assert before['flux'] == after['flux']
                replay_cases += 1
    coordinates.reference = reference
    points = {}
    for kind in ['closed', 'open']:
        path = Path('references/data/wilson-landis-published-curves')/f'fig2-{kind}-flux.csv'
        paths.append(path); points[kind] = np.genfromtxt(path, delimiter=',', names=True)
    records = []
    for exponent in [1, 2, 3]:
        base = dict(h=.25, opening=.01, scaled=True, permeability=.001,
                    darcy_exponent=exponent)
        source = points['closed']; peak = np.max(abs(source['value']))
        def objective(log_delta):
            row = dict(base, critical_stretch=1+10**log_delta)
            return float(np.mean(((coordinates.profile(row, source['x'])-source['value'])/peak)**2))
        fit = minimize_scalar(objective, bounds=(-4., 1.), method='bounded',
                              options={'xatol': 1e-6})
        assert fit.success
        cutoff = 1+10**float(fit.x)
        panels = []
        for kind, aperture in [('closed', .01), ('open', 2.)]:
            data = points[kind]
            q = coordinates.profile(dict(base, opening=aperture, critical_stretch=cutoff), data['x'])
            error = q-data['value']; scale = np.max(abs(data['value']))
            panels.append(dict(panel=kind, used_for_identification=kind == 'closed',
                peak_normalized_maximum_error=float(np.max(abs(error))/scale),
                RMS_peak_normalized_error=float(np.sqrt(np.mean(error**2))/scale),
                points_within_digitized_half_stroke=int(np.sum(abs(error) <= data['half_stroke_width'])),
                points=len(data)))
        records.append(dict(darcy_exponent=exponent, fitted_cutoff=cutoff, panels=panels))
    out.write_text(json.dumps(dict(scope=__doc__, exponent4_exact_replay_cases=replay_cases,
        cutoff_search_range=[1.0001, 11.], fixed_mesh=.25, fixed_permeability=.001,
        records=records, open_profile_is_holdout=True,
        source_input_identified=False, compiled_new_exponents_verified=False,
        physical_or_KGD_parameters_changed=False, figure2_recovery_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, records, flush=True)


if __name__ == '__main__':
    main()
