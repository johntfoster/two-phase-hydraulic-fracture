"""Prescribed-opening strip with the intrinsic closure and the element-opening correction.

A strip of reference width 200 contains one fully damaged element of width h
whose prescribed normal displacement increases by the aperture a; damage decays
as exp(-dist/2) outside it.  Flow is driven by a unit mean pressure gradient.
The intrinsic phase-volume-weighted Brinkman closure is used, with the
flow weights g_D = (1 - alpha)^n, g_S = alpha^2 (n = --drag-exponent; n = 0
restores the legacy g_D = g(alpha), g_S = 1 - g(alpha)), with or without the element-opening viscosity
factor phi_f (lambda/(lambda-1))^3 (smooth Wilson--Landis Appendix C form).
The integrated relative volume flow is compared with the slit value a^3/12.
"""
import argparse
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'validation/reference_model/wilson_landis'))
import fixed_strip as source  # noqa: E402


def two_phase(text, sg):
    """Add gas at uniform saturation sg with its own flux variable and flow balance."""
    text = text.replace('[Variables]\n', "[Variables]\n  [qg]\n    order = SECOND\n    initial_condition = 1e-14\n  []\n", 1)
    text = text.replace('[AuxVariables]\n', f"[AuxVariables]\n  [sg]\n    initial_condition = {sg}\n  []\n"
                        "  [volume_flux_g]\n    family = MONOMIAL\n    order = CONSTANT\n  []\n", 1)
    text = text.replace('    type = ADReferenceDamageEnergy\n', '    type = ADReferenceDamageEnergy\n    gas_saturation = sg\n', 1)
    i = text.index('  [flow]\n'); j = text.index('  []\n', i) + len('  []\n')
    gas = text[i:j].replace('[flow]', '[flow_g]').replace('phase = w', 'phase = g').replace("'zero q'", "'zero qg'")
    gas = gas.replace('fracture_water_', 'fracture_gas_').replace('fracture_pressure_w', 'fracture_pressure_g')
    text = text[:j] + gas + text[j:]
    text = text.replace('[Kernels]\n', "[Kernels]\n  [momentum_g]\n    type = ADFractureWeakBalance\n    variable = qg\n"
                        "    local = fracture_momentum_local_g_1\n    gradient = fracture_momentum_gradient_g_1\n  []\n", 1)
    text = text.replace('[BCs]\n', "[BCs]\n  [farfield_g]\n    type = DirichletBC\n    variable = qg\n    boundary = '0 1'\n    value = 1e-14\n  []\n", 1)
    text = text.replace('[AuxKernels]\n', "[AuxKernels]\n  [volume_flux_g]\n    type = ADMaterialRealVectorValueAux\n    variable = volume_flux_g\n"
                        "    property = fracture_volume_gradient_g\n    factor = -1\n    component = 1\n    execute_on = 'INITIAL TIMESTEP_END'\n  []\n", 1)
    text = text.replace('[Postprocessors]\n', "[Postprocessors]\n  [flow_g]\n    type = ElementIntegralVariablePostprocessor\n    variable = volume_flux_g\n  []\n", 1)
    return text


def add_to_block(text, name, lines):
    i = text.index('  [' + name + ']\n'); j = text.index('  []\n', i)
    return text[:j] + ''.join(f'    {l}\n' for l in lines) + text[j:]


def slit_k(S_g, mu_ratio):
    """eq:slit-relperm: water on the walls, gas in the core; mu_ratio = mu_g/mu_w."""
    S_w = 1 - S_g
    return S_w ** 2 * (3 - S_w) / 2, S_g ** 3 + 1.5 * mu_ratio * S_g * (1 - S_g ** 2)


def generate(path, h, a, corrected, phi_s0, cutoff, sg=0.0, drag_exponent=8, layers=False, mu_g=1.0):
    source.generate(path, h, a, corrected, 1e-14, cutoff)
    text = path.read_text()
    for key in ("brinkman_shear = wilson_landis_flux_gradient\n", "wilson_landis_drag_exponent = 4\n"):
        lines = [l for l in text.splitlines(True) if l.strip() == key.strip()]
        assert len(lines) == 1, key
        text = text.replace(lines[0], '')
    for k, before, after in [('G', "'.375 0'", '.375'), ('K', "'.625 0'", '.625'),
                             ('K_s', "'10 1'", str(.625 / (1 - .00100625))),
                             ('reference_fraction', "'.8 0'", str(phi_s0)),
                             ('reference_density', "'1 1 1 1'", "'1 1 1'"), ('toughness', "'0 0'", '0'),
                             ('length', "'2 2'", '2'), ('degradation_shape', "'1.01 1.01'", '1.01')]:
        old = f'{k} = {before}'
        assert text.count(old) == 1, old
        text = text.replace(old, f'{k} = {after}')
    marker = 'type = ADReferenceDamageEnergy\n'
    text = text.replace(marker, marker + '    beta_s = 0\n' +
                        (f'    flow_drag_exponent = {drag_exponent}\n' if drag_exponent else ''))
    if sg:
        text = two_phase(text, sg)
        if mu_g != 1.0:
            i = text.index('  [flow_g]\n'); j = text.index('  []\n', i)
            text = text[:i] + text[i:j].replace('    viscosity = 1\n', f'    viscosity = {mu_g!r}\n') + text[j:]
        if layers:
            text = add_to_block(text, 'flow', ['slit_layer = wall', 'other_fraction = fracture_gas_fraction',
                                               f'other_viscosity = {mu_g!r}'])
            text = add_to_block(text, 'flow_g', ['slit_layer = core', 'other_fraction = fracture_water_fraction',
                                                 'other_viscosity = 1'])
    path.write_text(text)


def run(args):
    app, h, a, corrected, phi_s0, cutoff, sg, n, layers, mu_g = args
    name = (f'h{h:g}-a{a:g}-' + ('corr' if corrected else 'raw') + f'-phi{phi_s0:g}' + (f'-sg{sg:g}' if sg else '') +
            f'-n{n}' + ('-layers' if layers else '') + (f'-mug{mu_g:g}' if mu_g != 1 else ''))
    rt = ROOT / '.agent-runtime/application/slit-aperture'; rt.mkdir(parents=True, exist_ok=True)
    out = ROOT / 'build/application/slit-aperture'; out.mkdir(parents=True, exist_ok=True)
    deck = rt / (name + '.i'); generate(deck, h, a, corrected, phi_s0, cutoff, sg, n, layers, mu_g)
    with (rt / (name + '.log')).open('w') as log:
        res = subprocess.run([app, '--n-threads=1', '-i', str(deck), 'Outputs/file_base=' + str(out / name)],
                             stdout=log, stderr=subprocess.STDOUT)
    row = dict(h=h, a=a, corrected=corrected, phi_s0=phi_s0, cutoff=cutoff, sg=sg, drag_exponent=n,
               slit_layers=layers, mu_g=mu_g, exit=res.returncode)
    if res.returncode == 0:
        last = list(csv.DictReader((out / (name + '.csv')).open()))[-1]
        flow = float(last['flow'])
        sw = 1 - sg
        row.update(flow=flow, slit=a ** 3 / 12, ratio=flow / (sw * a ** 3 / 12) if a else None)
        if sg:
            row.update(flow_g=float(last['flow_g']), ratio_g=float(last['flow_g']) / (sg * a ** 3 / 12) if a else None)
            # Reference: layered slit flow k_f a^3/(12 mu_f) (or fraction-weighted S_f a^3/(12 mu_f)).
            kw, kg = slit_k(sg, mu_g) if layers else (1 - sg, sg)
            row.update(k_w=kw, k_g=kg, ref_w=kw * a ** 3 / 12, ref_g=kg * a ** 3 / 12 / mu_g,
                       err_w=flow / (kw * a ** 3 / 12) - 1 if a else None,
                       err_g=float(last['flow_g']) / (kg * a ** 3 / 12 / mu_g) - 1 if a else None)
    print(json.dumps(row), flush=True)
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--app', required=True)
    p.add_argument('--phi', type=float, nargs='+', default=[.999])
    p.add_argument('--cutoff', type=float, default=1.0001)
    p.add_argument('--hs', type=float, nargs='+', default=[.5, .25, .125])
    p.add_argument('--apertures', type=float, nargs='+',
                   default=[1e-3, 3e-3, .01, .03, .1, .3, 1., 3., 10.])
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--sg', type=float, default=0.0, help='Uniform gas saturation; nonzero adds a gas flux field.')
    p.add_argument('--drag-exponent', type=int, default=8)
    p.add_argument('--slit-layers', action='store_true', help='eq:slit-relperm, water on the walls')
    p.add_argument('--mu-g', type=float, default=1.0, help='gas viscosity (water viscosity is 1)')
    p.add_argument('--sgs', type=float, nargs='+', default=None, help='several uniform gas saturations')
    p.add_argument('--out', default='build/application/slit-aperture-check.json')
    a = p.parse_args()
    app = str((ROOT / a.app).resolve())
    sgs = a.sgs if a.sgs else [a.sg]
    cases = [(app, h, x, c, ph, a.cutoff, sg, a.drag_exponent, a.slit_layers, a.mu_g)
             for sg in sgs for ph in a.phi for h in a.hs for x in a.apertures for c in (False, True)]
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        rows = list(pool.map(run, cases))
    (ROOT / a.out).write_text(json.dumps(dict(scope=__doc__, cases=rows), indent=1))


if __name__ == '__main__':
    main()
