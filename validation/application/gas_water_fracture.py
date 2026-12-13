#!/usr/bin/env python3
"""Gas--water fluid-driven fracture in a confined, partially saturated porous solid.

Generates a MOOSE input from the current production gas--water fracture input
(both-phase entropy viscosity, intrinsic Newtonian closure, finite grain
compliance, EG pressure/saturation, Q2 displacement) with:
  * a graded QUAD9 mesh refined in a band along the crack path,
  * normalized material data in the finite-opening regime,
  * a seed crack |x-3|<=1, y=3, and a compact injection source at (3,3).
Every object is a production object traced in moose_app/EQUATION_MAP.md.
"""
from pathlib import Path
import argparse, json, re, subprocess, hashlib, os, sys

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / '.agent-runtime/reference-model/maintained-pressure-capillary-n8-gradient-mpi2-r1/flow.i'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def replace_block(text, path, body):
    """Replace a top-level or one-level-nested block given as 'Top' or 'Top/name'."""
    parts = path.split('/')
    if len(parts) == 1:
        pat = re.compile(r'^\[' + parts[0] + r'\]\n.*?^\[\]\n', re.S | re.M)
        new = '[' + parts[0] + ']\n' + body + '[]\n'
    else:
        top, name = parts
        start = text.index('[' + top + ']\n')
        pat = re.compile(r'^  \[' + re.escape(name) + r'\]\n.*?^  \[\]\n', re.S | re.M)
        m = pat.search(text, start)
        assert m, path
        return text[:m.start()] + '  [' + name + ']\n' + body + '  []\n' + text[m.end():]
    m = pat.search(text)
    assert m, path
    return text[:m.start()] + new + text[m.end():]


def set_param(text, block_path, key, value):
    top, name = block_path.split('/')
    start = text.index('[' + top + ']\n')
    bstart = text.index('  [' + name + ']\n', start)
    bend = text.index('  []\n', bstart)
    block = text[bstart:bend]
    if re.search(r'^    ' + re.escape(key) + r' = ', block, re.M):
        block = re.sub(r'^    ' + re.escape(key) + r' = .*$', f'    {key} = {value}', block, flags=re.M)
    else:
        block = block + f'    {key} = {value}\n'
    return text[:bstart] + block + text[bend:]


def remove_block(text, block_path):
    top, name = block_path.split('/')
    start = text.index('[' + top + ']\n')
    bstart = text.index('  [' + name + ']\n', start)
    bend = text.index('  []\n', bstart) + len('  []\n')
    return text[:bstart] + text[bend:]


def graded(lo, hi, band_lo, band_hi, h_band, h_far, mid=0.0, h_mid=None):
    """Segments far | mid | band | mid | far with counts; mid is the width of a transition zone."""
    segs, counts = [], []
    h_mid = h_mid or h_far
    pts = ((lo, band_lo - mid, h_far), (band_lo - mid, band_lo, h_mid), (band_lo, band_hi, h_band),
           (band_hi, band_hi + mid, h_mid), (band_hi + mid, hi, h_far))
    for a, b, h in pts:
        if b - a <= 0:
            continue
        n = max(1, round((b - a) / h))
        segs.append(b - a); counts.append(n)
    return segs, counts


def generate(a):
    t = TEMPLATE.read_text()
    # Square domain of side L centred on the crack centre (3,3).
    L = a.L; lo = 3 - L / 2
    xs, ix = graded(lo, lo + L, 3 - a.band_x, 3 + a.band_x, a.h, a.h_far, a.mid, a.h_mid)
    ys, iy = graded(lo, lo + L, 3 - a.band_y, 3 + a.band_y, a.h, a.h_far, a.mid, a.h_mid)
    fmt = lambda v: "'" + ' '.join(f'{x:.12g}' for x in v) + "'"
    mesh = (f"  [base]\n    type = CartesianMeshGenerator\n    dim = 2\n    dx = {fmt(xs)}\n    ix = {fmt(ix)}\n"
            f"    dy = {fmt(ys)}\n    iy = {fmt(iy)}\n  []\n"
            "  [shifted]\n    type = TransformGenerator\n    input = base\n    transform = TRANSLATE\n"
            f"    vector_value = '{lo:.12g} {lo:.12g} 0'\n  []\n"
            "  [domain]\n    type = ElementOrderConversionGenerator\n    input = shifted\n    conversion_type = SECOND_ORDER\n  []\n"
            "  [starter]\n    type = BoundingBoxNodeSetGenerator\n    input = domain\n    new_boundary = starter\n"
            "    bottom_left = '2 2.99999999 0'\n    top_right = '4 3.00000001 0'\n  []\n")
    t = replace_block(t, 'Mesh', mesh)
    # Initial gas saturation.
    t = set_param(t, 'Variables/sg', 'initial_condition', a.sg0)
    # Seed crack: AT2-type exponential profile with the material length.
    ell0 = a.length / 2
    t = set_param(t, 'Functions/starter', 'expression', f"'exp(-sqrt(max(abs(x-3)-1,0)^2+(y-3)^2)/{2*ell0})'")
    # Compact quartic injection source of half-width r centred at (3,3).
    r = a.source_radius; ry = a.source_ry or r; c = 225 / (256 * r * ry)
    bump = f"if(abs(x-3)<{r} & abs(y-3)<{ry},{c:.17g}*(1-((x-3)/{r})^2)^2*(1-((y-3)/{ry})^2)^2,0)"
    on = f"t>{a.dt_prepare + 1e-10}"
    t = set_param(t, 'Functions/water_source', 'expression', f"'if({on},{a.rate*(1-a.gas_fraction)}*({bump}),0)'")
    t = set_param(t, 'Functions/gas_source', 'expression', f"'if({on},{a.rate*a.gas_fraction}*({bump}),0)'")
    # ICs: zero displacement, seed-crack damage profile.
    ics = ("  [d]\n    type = FunctionIC\n    variable = d\n    function = starter\n  []\n")
    t = replace_block(t, 'ICs', ics)
    t = remove_block(t, 'UserObjects/prepared_fields')
    # Material data.
    m = 'Materials/active'
    for k, v in dict(G=a.G, K=a.K, K_s=a.Ks, reference_fraction=a.phi_s0,
                     reference_density=f"'{a.rho_s} {a.rho_g} {a.rho_w}'",
                     fluid_bulk=f"'{a.Kg} {a.Kw}'", toughness=a.Gcs, length=a.length,
                     capillary_curvature=a.pc_curv, beta_s=a.beta_s).items():
        t = set_param(t, m, k, v)
    for ph, mu in (('g', a.mu_g), ('w', a.mu_w)):
        for blk in (f'Materials/flow_{ph}', f'Materials/eg_transport_{ph}'):
            t = set_param(t, blk, 'viscosity', mu)
            t = set_param(t, blk, 'permeability', a.kappa)
        t = set_param(t, f'Materials/intrinsic_pressure_gradient_{ph}', 'capillary_curvature', a.pc_curv)
    # eq:crack-capillary-quadratic: c(alpha) = c_R + m(alpha)(c_F - c_R), m = alpha^2(3 - 2 alpha).
    cF = a.pc_curv if a.crack_pc_curv is None else a.crack_pc_curv
    t = set_param(t, m, 'crack_capillary_curvature', cF)
    for ph in ('g', 'w'):
        t = set_param(t, f'Materials/intrinsic_pressure_gradient_{ph}', 'crack_capillary_curvature', cF)
        t = set_param(t, f'Materials/intrinsic_pressure_gradient_{ph}', 'damage', 'd')
    t = set_param(t, 'Materials/eg_pressure_enrichment_g', 'coupled_variables', "'pressure_cell saturation_cell d'")
    t = set_param(t, 'Materials/eg_pressure_enrichment_g', 'expression',
                  f"'pressure_cell+({a.pc_curv!r}+({cF - a.pc_curv!r})*d^2*(3-2*d))*saturation_cell'")
    if a.slit_layers:
        # eq:slit-relperm: water on the walls, gas in the core of the crack.
        for ph, layer, other, mu_o in (('g', 'core', 'fracture_water_fraction', a.mu_w),
                                       ('w', 'wall', 'fracture_gas_fraction', a.mu_g)):
            t = set_param(t, f'Materials/flow_{ph}', 'slit_layer', layer)
            t = set_param(t, f'Materials/flow_{ph}', 'other_fraction', other)
            t = set_param(t, f'Materials/flow_{ph}', 'other_viscosity', mu_o)
    if a.aperture_cutoff:
        # Element-opening correction (manuscript eq:apparent-viscosity), weighted by total fluid fraction.
        stretch = ("  [stretch]\n    type = ADQ1ApparentViscosityStretch\n    displacement_x = ux\n    displacement_y = uy\n"
                   "    use_vertex_reconstruction = true\n  []\n")
        t = t.replace('[Materials]\n', '[Materials]\n' + stretch, 1)
        for ph in ('g', 'w'):
            t = set_param(t, f'Materials/flow_{ph}', 'minimum_open_stretch', a.aperture_cutoff)
            t = set_param(t, f'Materials/flow_{ph}', 'smooth_viscosity_scaling', 'true')
            t = set_param(t, f'Materials/flow_{ph}', 'apparent_viscosity_stretch', 'fracture_apparent_viscosity_stretch')
            if a.element_mean_fraction:
                t = set_param(t, f'Materials/flow_{ph}', 'element_mean_fraction', 'true')
            t = set_param(t, f'Materials/eg_transport_{ph}', 'shear_viscosity', f'fracture_flow_viscosity_{ph}')
    # eq:flow-weights: g_D=(1-alpha)^n, g_S=alpha^2 from the damage-energy material (shared by
    # flow and EG transport); zero keeps the legacy g_D=g(alpha), g_S=1-g(alpha).
    t = set_param(t, 'Materials/active', 'flow_drag_exponent', a.drag_exponent)
    if a.fraction_floor:
        for ph in ('g', 'w'):
            t = set_param(t, f'Materials/eg_transport_{ph}', 'fraction_floor', a.fraction_floor)
    if a.saturation_tolerance:
        t = set_param(t, 'Materials/active', 'saturation_tolerance', a.saturation_tolerance)
    # Nodal (lumped) storage in the continuous pressure and saturation rows; the
    # cell rows keep the consistent storage and so exact local conservation.
    if a.lumped:
        for k in ('pw_g', 'pw_w', 'sg_g'):
            t = set_param(t, f'Kernels/{k}', 'lumped', 'true')
    # The enrichment rows lump with the same nodal rule, so that both sets of rows conserve
    # the same (lumped) phase mass and the gauge multipliers stay zero.
    if a.lumped_cells:
        for k, v in (('pressure_cell_g', 'pw'), ('pressure_cell_w', 'pw'), ('saturation_cell_g', 'sg')):
            t = set_param(t, f'Kernels/{k}', 'lumped', 'true')
            t = set_param(t, f'Kernels/{k}', 'lumping_variable', v)
        # The phase masses those balances conserve: the property summed with the nodal rule.
        lm = ''.join(f"  [lumped_mass_{ph}]\n    type = LumpedElementIntegralMaterialProperty\n"
                     f"    mat_prop = fracture_{name}_reference_mass\n    lumping_variable = pw\n"
                     f"    execute_on = 'INITIAL TIMESTEP_END'\n  []\n" for ph, name in (('g', 'gas'), ('w', 'water')))
        t = t.replace('[Postprocessors]\n', '[Postprocessors]\n' + lm, 1)
    # Small damage viscosity for regularized, effectively rate-independent growth.
    t = set_param(t, 'Kernels/damage', 'rate_coefficient', a.damage_viscosity)
    # Extra observables.
    extra = ''
    for name, var, pt in (('inlet_pressure', 'pw', '3 3 0'), ('opening_centre', 'uy', '3 3.4 0')):
        extra += f"  [{name}]\n    type = PointValue\n    variable = {var}\n    point = '{pt}'\n    execute_on = 'INITIAL TIMESTEP_END'\n  []\n"
    extra += "  [damaged_area]\n    type = ElementIntegralVariablePostprocessor\n    variable = d\n    execute_on = 'INITIAL TIMESTEP_END'\n  []\n"
    t = t.replace('[Postprocessors]\n', '[Postprocessors]\n' + extra, 1)
    # Executioner.
    exe = (f"  petsc_options = '-snes_converged_reason'\n  automatic_scaling = true\n  compute_scaling_once = false\n"
           f"  off_diagonals_in_auto_scaling = true\n  type = Transient\n  scheme = implicit-euler\n  solve_type = NEWTON\n"
           f"  end_time = {a.end}\n  dtmin = {a.dt/256}\n  nl_abs_tol = {a.abs_tol}\n  nl_rel_tol = 1e-8\n  nl_max_its = 25\n"
           f"  [TimeStepper]\n    type = IterationAdaptiveDT\n    dt = {a.dt_prepare}\n    optimal_iterations = 8\n"
           f"    growth_factor = 1.5\n    cutback_factor = 0.5\n    timestep_limiting_postprocessor = dt_cap\n  []\n"
           f"  [Quadrature]\n{'    type = GAUSS_LOBATTO' + chr(10) if a.lumped else ''}    order = FIFTH\n  []\n"
           f"  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'\n"
           f"  petsc_options_value = '{a.snes_type} preonly lu mumps'\n")
    t = replace_block(t, 'Executioner', exe)
    t = t.replace('[Postprocessors]\n', f"[Postprocessors]\n  [dt_cap]\n    type = FunctionValuePostprocessor\n    function = '{a.dt}'\n    execute_on = 'INITIAL TIMESTEP_END'\n  []\n", 1)
    t = t.replace('  checkpoint = true\n', '  checkpoint = true\n  [exo]\n    type = Exodus\n    time_step_interval = 1\n  []\n', 1).replace('  exodus = true\n', '', 1)
    return t


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True)
    p.add_argument('--h', type=float, default=0.1); p.add_argument('--h-far', type=float, default=0.5)
    p.add_argument('--L', type=float, default=6.0, help='domain side, centred on the crack')
    p.add_argument('--mid', type=float, default=0.0, help='width of the transition zone outside the band')
    p.add_argument('--h-mid', type=float, default=None)
    p.add_argument('--band-x', type=float, default=2.5); p.add_argument('--band-y', type=float, default=0.75)
    p.add_argument('--sg0', type=float, default=0.1); p.add_argument('--gas-fraction', type=float, default=0.0)
    p.add_argument('--rate', type=float, default=0.05); p.add_argument('--source-radius', type=float, default=0.3)
    p.add_argument('--source-ry', type=float, default=None, help='half-height across the crack; default: source radius')
    p.add_argument('--snes-type', default='vinewtonrsls'); p.add_argument('--lumped', action='store_true'); p.add_argument('--lumped-cells', action='store_true', help='with --lumped: lump the enrichment rows too (r11)'); p.add_argument('--dt', type=float, default=0.05); p.add_argument('--dt-prepare', type=float, default=0.05)
    p.add_argument('--end', type=float, default=4.0)
    p.add_argument('--G', type=float, default=1.0); p.add_argument('--K', type=float, default=2.5)
    p.add_argument('--Ks', type=float, default=25.0); p.add_argument('--phi-s0', type=float, default=0.8)
    p.add_argument('--beta-s', type=float, default=0.04)
    p.add_argument('--rho-s', type=float, default=2.6); p.add_argument('--rho-g', type=float, default=0.1); p.add_argument('--rho-w', type=float, default=1.0)
    p.add_argument('--Kg', type=float, default=0.3); p.add_argument('--Kw', type=float, default=10.0)
    p.add_argument('--mu-g', type=float, default=0.02); p.add_argument('--mu-w', type=float, default=1.0)
    p.add_argument('--kappa', type=float, default=1e-4)
    p.add_argument('--pc-curv', type=float, default=0.01)
    p.add_argument('--crack-pc-curv', type=float, default=None, help='c_F of eq:crack-capillary; default: equal to --pc-curv')
    p.add_argument('--slit-layers', action='store_true', help='eq:slit-relperm stratified crack relative permeabilities')
    p.add_argument('--Gcs', type=float, default=0.12); p.add_argument('--length', type=float, default=0.4)
    p.add_argument('--damage-viscosity', type=float, default=1e-4)
    p.add_argument('--abs-tol', type=float, default=1e-10)
    p.add_argument('--np', type=int, default=4)
    p.add_argument('--app', default=str(ROOT / '.agent-runtime/maintained-pressure-work-source-r1/moose_app/four_phase_fracture-opt'))
    p.add_argument('--write-only', action='store_true')
    p.add_argument('--fraction-floor', type=float, default=0.0)
    p.add_argument('--saturation-tolerance', type=float, default=0.0)
    p.add_argument('--drag-exponent', type=int, default=8, help='g_D=(1-alpha)^n, g_S=alpha^2; zero: g_D=g, g_S=1-g')
    p.add_argument('--aperture-cutoff', type=float, default=0.0, help='lambda_c; zero disables the element-opening correction.')
    p.add_argument('--element-mean-fraction', action='store_true',
                   help='element-mean fractions in the corrected shear closure (eq:apparent-viscosity)')
    a = p.parse_args()
    run = ROOT / '.agent-runtime/application' / a.name; run.mkdir(parents=True, exist_ok=True)
    out = ROOT / 'build/application'; out.mkdir(parents=True, exist_ok=True)
    deck = run / 'flow.i'; deck.write_text(generate(a))
    meta = dict(vars(a), template=str(TEMPLATE.relative_to(ROOT)), template_sha256=sha(TEMPLATE),
                generator_sha256=sha(__file__), input_sha256=sha(deck))
    (run / 'parameters.json').write_text(json.dumps(meta, indent=2) + '\n')
    if a.write_only:
        print(deck); return
    cmd = ['mpiexec', '-n', str(a.np), a.app, '--n-threads=1', '-i', str(deck), f'Outputs/file_base={out / a.name}']
    with (run / 'run.log').open('w') as log:
        rc = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=ROOT,
                             env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
    meta['exit_code'] = rc
    (run / 'parameters.json').write_text(json.dumps(meta, indent=2) + '\n')
    sys.exit(rc)


if __name__ == '__main__':
    main()
