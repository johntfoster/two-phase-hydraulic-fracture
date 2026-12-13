#!/usr/bin/env python3
"""Circular KGD with the paper's own flow closure (Eqs. rate-potential, flow-weights).

Reuses the matched-benchmark recipe (finite material with beta_s = 0, circular
modal exterior, opening scale eta, corner geometry) but replaces the
Wilson--Landis comparison closure by the theory closure:
  * intrinsic Newtonian shear (no flux-gradient measure, no printed trace),
  * Wilson--Landis indicator weights g_D = (1-alpha)^8, g_S = alpha^2, computed by the
    damage-energy material (flow_drag_exponent) so flow and EG transport share them,
  * physical viscosity unless --aperture-correction is given,
  * Brinkman pressure-penalty weight (eq:active-eg-brinkman-mobility).
With --aperture-correction the Wilson--Landis element-opening viscosity factor
is applied to the intrinsic shear term as a stated discretization correction
(requires a binary that permits it).

All other command-line options pass through to circular_explicit_grain_mpi.py.
"""
from pathlib import Path
import argparse, sys

HERE = Path(__file__).resolve()
WL = HERE.parents[1] / 'reference_model/wilson_landis'
sys.path.insert(0, str(WL)); sys.path.insert(0, str(WL.parent))
import circular_kgd as workflow  # noqa: E402
import circular_explicit_grain_mpi as explicit  # noqa: E402

WL_KEYS = ('brinkman_shear', 'wilson_landis_drag_exponent', 'minimum_open_stretch',
           'smooth_viscosity_scaling', 'apparent_viscosity_stretch', 'wilson_landis_trace_form')


def main():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument('--aperture-correction', action='store_true')
    p.add_argument('--element-mean-fraction', action='store_true',
                   help='element-mean fractions in the corrected shear closure (eq:apparent-viscosity)')
    p.add_argument('--drag-exponent', type=int, default=8,
                   help='g_D=(1-alpha)^n, g_S=alpha^2; zero ties g_D to the elastic degradation')
    a, remaining = p.parse_known_args()
    base_render = workflow.render
    base_decks = workflow.decks

    def render(parts, tail):
        mats = parts['Materials']
        for blk in mats.values():
            if isinstance(blk, dict) and blk.get('type') == 'ADReferenceDamageEnergy':
                blk['flow_drag_exponent'] = a.drag_exponent
        if 'flow' in mats:
            flow = mats['flow']
            cutoff = flow.get('minimum_open_stretch')
            for k in WL_KEYS:
                flow.pop(k, None)
            if a.aperture_correction:
                flow.update(minimum_open_stretch=cutoff, smooth_viscosity_scaling='true',
                            apparent_viscosity_stretch='fracture_apparent_viscosity_stretch')
                if a.element_mean_fraction:
                    flow['element_mean_fraction'] = 'true'
            else:
                mats.pop('stretch', None)
            block = mats['transport'].get('block')
            mats['transport'] = dict(type='ReferenceEGBrinkmanTransport', prefix='eg_w',
                density='fracture_intrinsic_density_w', porosity='fracture_water_fraction',
                phase_fraction='fracture_water_fraction', relative_permeability='unit_relative_k',
                log_mobility_sensitivity='log_sensitivity',
                negative_volume_flux='fracture_volume_gradient_w',
                viscosity=flow['viscosity'], permeability=flow['permeability'])
            if a.aperture_correction:
                mats['transport']['shear_viscosity'] = 'fracture_flow_viscosity_w'
            mats['unit_relative_k'] = dict(type='ADGenericConstantMaterial',
                                           prop_names='unit_relative_k', prop_values=1)
            for name in ('transport', 'unit_relative_k'):
                if block is not None:
                    mats[name]['block'] = block
        return base_render(parts, tail)

    def decks(runtime, args):
        parts, tail, parameters = base_decks(runtime, args)
        parameters.update(flow_closure=('theory: intrinsic Newtonian shear, ' + (f'g_D=(1-alpha)^{a.drag_exponent}, g_S=alpha^2' if a.drag_exponent else 'g_D=g(alpha), g_S=1-g(alpha)')),
                          darcy_exponent=None, printed_trace=False,
                          aperture_correction=bool(a.aperture_correction),
                          element_mean_fraction=bool(a.element_mean_fraction),
                          apparent_viscosity_geometry='source_Q1_vertex_reconstruction' if a.aperture_correction else None,
                          driver=str(HERE))
        return parts, tail, parameters

    workflow.render = render
    workflow.decks = decks
    sys.argv = [sys.argv[0], *remaining]
    explicit.main()


if __name__ == '__main__':
    main()
