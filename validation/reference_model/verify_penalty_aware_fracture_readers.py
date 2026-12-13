"""Check penalty-dependent facet work and regress the bound four-step fracture readers."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from both_phase_entropy_forms import facet_flux, facet_work


def fixed_state_controls():
    common = dict(nu_left=.3, nu_right=.25, grad_left=np.array([.4, -.2]),
                  grad_right=np.array([-.1, .3]), saturation_jump=.12,
                  normal=np.array([1., 0.]), h=.5)
    records = []
    for penalty in (4., 100., 1000.):
        flux, work = {}, {}
        for phase, density, test in (
                ('g', (1., 2.), (.2, [.2, .1], [.1, -.3])),
                ('w', (4., 7.), (.5, [-.4, .3], [.5, .2]))):
            flux[phase] = facet_flux(*density, phase=phase, penalty=penalty, **common)
            work[phase] = facet_work(*density, phase=phase, penalty=penalty,
                test_jump=test[0], test_gradient_left=np.array(test[1]),
                test_gradient_right=np.array(test[2]), **common)['total']
            reversed_face = dict(common, normal=-common['normal'],
                saturation_jump=-common['saturation_jump'], grad_left=common['grad_right'],
                grad_right=common['grad_left'], nu_left=common['nu_right'],
                nu_right=common['nu_left'])
            reverse = facet_flux(*density[::-1], phase=phase, penalty=penalty, **reversed_face)
            assert abs(reverse+flux[phase]) < 1e-12
            zero_nu = dict(common, nu_left=0., nu_right=0.)
            assert facet_flux(*density, phase=phase, penalty=penalty, **zero_nu) == 0
            constant = dict(common, grad_left=np.zeros(2), grad_right=np.zeros(2), saturation_jump=0.)
            assert facet_flux(*density, phase=phase, penalty=penalty, **constant) == 0
        # Independent hand substitution: normal gradient terms and penalty
        # terms are kept separately, including each chemical-test adjoint.
        expected_flux = dict(g=-.035+.096*penalty, w=.1525-.354*penalty)
        expected_work = dict(g=.2*expected_flux['g']-.0066,
                             w=.5*expected_flux['w']+.0237)
        assert all(abs(flux[a]-expected_flux[a]) < 1e-12 for a in flux)
        assert all(abs(work[a]-expected_work[a]) < 1e-12 for a in work)
        equal = sum(facet_flux(2., 3., phase=a, penalty=penalty, **common) for a in ('g', 'w'))
        assert equal == 0
        assert abs(sum(flux.values())) > .1
        exchanged = dict(common, grad_left=-common['grad_left'], grad_right=-common['grad_right'],
                         saturation_jump=-common['saturation_jump'])
        assert abs(facet_flux(4., 7., phase='g', penalty=penalty, **exchanged)-flux['w']) < 1e-12
        old_penalty_defect = abs(flux['w']-facet_flux(4., 7., phase='w', penalty=4., **common))
        if penalty != 4:
            assert old_penalty_defect > 1
        records.append(dict(penalty=penalty, phase_flux=flux, phase_work=work,
                            equal_density_total=equal, old_penalty_negative_control=old_penalty_defect))
    return records


def compare_numbers(old, new, path=''):
    if isinstance(old, dict):
        values = []
        for key, value in old.items():
            if key in ('bindings', 'elapsed_seconds', 'CPU_seconds'):
                continue
            values.extend(compare_numbers(value, new[key], path+'/'+key))
        return values
    if isinstance(old, list):
        assert len(old) == len(new), path
        return sum((compare_numbers(a, b, path+'/'+str(k)) for k, (a, b) in enumerate(zip(old, new))), [])
    if isinstance(old, (float, int)) and not isinstance(old, bool):
        assert np.isclose(old, new, atol=1e-18, rtol=1e-12), (path, old, new)
        return [abs(float(old)-float(new))]
    if isinstance(old, bool):
        assert old == new, path
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--case', default='both-phase-ev-gas-water-n24-four-step-r1')
    parser.add_argument('--mass', required=True)
    parser.add_argument('--fluid-work', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    bindings = {}
    regressions = {}
    for kind, suffix, fresh in [('mass', 'mass-r1', args.mass),
                              ('fluid-work', 'fluid-work-r1', args.fluid_work)]:
        paths = [evidence/(args.case+'-'+suffix+'.json'), evidence/(fresh+'.json')]
        old, new = [json.loads(p.read_text()) for p in paths]
        assert old['passed'] and new['passed'] and old['case'] == new['case'] == args.case
        assert new['entropy_face_penalty'] == new['pressure_face_penalty'] == 4
        for record in (old, new):
            for path, digest in record['bindings'].items():
                assert sha(path) == digest, path
        differences = compare_numbers(old, new)
        regressions[kind] = dict(passed=True, compared_numbers=len(differences),
                                  maximum_absolute_difference=max(differences))
        bindings.update({str(p): sha(p) for p in paths})
    for path in [Path(__file__), Path(__file__).with_name('audit_penalty_aware_fracture.py'),
                 Path(__file__).with_name('both_phase_entropy_forms.py'),
                 Path(__file__).with_name('fracture_entropy_penalty_input.py')]:
        bindings[str(path)] = sha(path)
    result = dict(passed=True, scope='Fixed-state facet controls at4/100/1000 and actual paired fracture reader regression at4. No PDE verification at100/1000.',
        fixed_state_controls=fixed_state_controls(), baseline_regressions=regressions,
        fracture_PDE_sensitivity_at_100_or_1000_verified=False, bindings=bindings)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(output, regressions, flush=True)


if __name__ == '__main__':
    main()
