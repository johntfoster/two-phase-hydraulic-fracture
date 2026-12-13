#!/usr/bin/env python3
"""Generate the rigid two-phase core flood using the fracture app's flow operators."""

import argparse
from pathlib import Path
import sys

from input_file import block, section


POROSITY = 0.25
TOTAL_FLUX = 0.25
INITIAL_SATURATION = 0.1
INLET_SATURATION = 0.9
PERMEABILITY_FLOOR = 1e-4


def fractional_flow(s):
    return (s**2 + PERMEABILITY_FLOOR) / (s**2 + (1 - s)**2 + 2 * PERMEABILITY_FLOOR)


def deck(cells, end, timestep, quadratic_flux=True, saturation_diffusion=0):
    if not quadratic_flux or saturation_diffusion:
        raise ValueError("Use quadratic phase fluxes and parent entropy viscosity; uniform diffusion is retired.")
    flux_options = {"order": "SECOND"} if quadratic_flux else {}
    variables = {
        "pressure": {},
        "pressure_cell": {"family": "MONOMIAL", "order": "CONSTANT"},
        "saturation": {"initial_condition": INITIAL_SATURATION},
        "saturation_cell": {"family": "MONOMIAL", "order": "CONSTANT"},
        "qg": flux_options,
        "qw": flux_options,
        "pressure_gauge": {"family": "SCALAR", "order": "FIRST"},
        "saturation_gauge": {"family": "SCALAR", "order": "FIRST"},
    }
    materials = {
        "active_energy": {
            "type": "ADReferenceDamageEnergy", "displacements": "disp", "damage": "zero",
            "pressure_w": "pressure", "pressure_enrichment": "pressure_cell",
            "gas_saturation": "saturation", "saturation_enrichment": "saturation_cell",
            "G": "'.45 .30'", "K": "'.90 .60'", "K_s": "'1e14 1e14'",
            "reference_fraction": "'.45 .30'", "reference_density": "'2 2 1 1'",
            "fluid_bulk": "'0 0'", "toughness": "'.04 .06'", "length": "'.6 .8'",
            "degradation_shape": "'1.01 1.01'",
        },
    }
    kernels, faces, constraints, integrals, bcs, functions = {}, {}, {}, {}, {}, {}
    for phase, saturation in (("g", "(saturation+saturation_cell)"),
                              ("w", "(1-saturation-saturation_cell)")):
        materials[f"relative_permeability_{phase}"] = {
            "type": "ADParsedMaterial", "property_name": f"kr_{phase}",
            "coupled_variables": "'saturation saturation_cell'",
            "expression": f"'{saturation}^2+{PERMEABILITY_FLOOR}'",
        }
        materials[f"momentum_{phase}"] = {
            "type": "ADFractureFluidBalance", "phase": phase, "velocity": f"q{phase}",
            "solid_velocity": "zero", "damage": "zero",
            "mass_property": f"fracture_{'gas' if phase=='g' else 'water'}_reference_mass",
            "fraction_property": f"fracture_{'gas' if phase=='g' else 'water'}_fraction",
            "fraction_gradient_property": f"fracture_{'gas' if phase=='g' else 'water'}_fraction_gradient",
            "pressure_property": f"fracture_pressure_{phase}", "viscosity": 1, "permeability": 1,
            "relative_permeability": f"kr_{phase}", "relative_volume_flux_form": "true",
            "include_inertia": "false",
        }
        kernels[f"momentum_{phase}"] = {
            "type": "ADFractureWeakBalance", "variable": f"q{phase}",
            "local": f"fracture_momentum_local_{phase}_0",
            "gradient": f"fracture_momentum_gradient_{phase}_0",
        }
        inlet = TOTAL_FLUX * fractional_flow(INLET_SATURATION)
        if phase == "w":
            inlet = TOTAL_FLUX - inlet
        functions[f"inlet_{phase}"] = {"type": "ConstantFunction", "value": inlet}
        bcs[f"inlet_momentum_{phase}"] = {"type": "DirichletBC", "variable": f"q{phase}",
                                          "boundary": "left", "value": inlet}
        for field in ("pressure", "saturation") if phase == "g" else ("pressure",):
            kernels[f"{field}_{phase}"] = {
                "type": "ADFractureWeakBalance", "variable": field,
                "gradient": f"fracture_mass_gradient_{phase}",
            }
            faces[f"{field}_{phase}"] = {
                "type": "ADFractureEnrichmentFlux", "variable": f"{field}_cell",
                "negative_volume_flux": f"fracture_volume_gradient_{phase}",
                "density": f"fracture_intrinsic_density_{phase}",
            }
            for variable in (field, f"{field}_cell"):
                bcs[f"inlet_{variable}_{phase}"] = {
                    "type": "ADFunctionNeumannBC", "variable": variable,
                    "boundary": "left", "function": f"inlet_{phase}",
                }
                bcs[f"outlet_{variable}_{phase}"] = {
                    "type": "ADFractureOpenMassFlux", "variable": variable,
                    "boundary": "right", "mass_gradient": f"fracture_mass_gradient_{phase}",
                }
        integrals[f"outlet_{phase}"] = {"type": "SideAverageValue", "variable": f"q{phase}",
                                       "boundary": "right"}

    # Separate reconstructed phase masses, not frozen porosity times saturation rate.
    for phase, rows in (("gas", ("pressure", "saturation")), ("water", ("pressure",))):
        for row in rows:
            for variable in (row, row+"_cell"):
                kernels[f"storage_{variable}_{phase}"] = {
                    "type": "ADFractureWeakBalance", "variable": variable,
                    "local": f"fracture_{phase}_mass_rate",
                }
        integrals[f"mass_{phase}"] = {
            "type": "ADElementIntegralMaterialProperty", "mat_prop": f"fracture_{phase}_reference_mass",
        }
    for variable in ("saturation", "saturation_cell"):
        integrals[f"integral_{variable}"] = {"type": "ElementIntegralVariablePostprocessor", "variable": variable}
    for field in ("pressure", "saturation"):
        kernels[f"{field}_gauge"] = {"type": "ScalarLagrangeMultiplier",
                                     "variable": f"{field}_cell", "lambda": f"{field}_gauge"}
        constraints[f"{field}_gauge"] = {"type": "AverageValueConstraint", "variable": f"{field}_gauge",
                                        "pp_name": f"integral_{field}_cell", "value": 0}
    integrals["integral_pressure_cell"] = {"type": "ElementIntegralVariablePostprocessor",
                                           "variable": "pressure_cell"}
    integrals["inlet_pressure"] = {"type": "ADSideAverageMaterialProperty", "property": "fracture_pressure_w", "boundary": "left"}
    for name,postprocessor in integrals.items():
        postprocessor["execute_on"] = "'INITIAL LINEAR TIMESTEP_END'" if name in ("integral_pressure_cell", "integral_saturation_cell") else "'INITIAL TIMESTEP_END'"
    auxiliary = {"zero": {"initial_condition": 0}, "disp": {"order": "SECOND", "initial_condition": 0}}
    auxiliary_kernels = {}
    for phase in ("gas", "water"):
        auxiliary[phase+"_mass_cell"] = {"family": "MONOMIAL", "order": "CONSTANT"}
        auxiliary_kernels[phase+"_mass_cell"] = {
            "type": "ADMaterialRealAux", "variable": phase+"_mass_cell",
            "property": "fracture_"+phase+"_reference_mass", "execute_on": "'INITIAL TIMESTEP_END'",
        }
    materials['eg_porosity']={'type':'ADParsedMaterial','property_name':'eg_porosity',
        'material_property_names':"'fracture_gas_fraction fracture_water_fraction'",
        'expression':"'fracture_gas_fraction+fracture_water_fraction'"}
    for phase in ('g','w'):
        argument='(saturation+saturation_cell)' if phase=='g' else '(1-saturation-saturation_cell)'
        materials['log_sensitivity_'+phase]={'type':'ADParsedMaterial','property_name':'log_sensitivity_'+phase,
            'coupled_variables':"'saturation saturation_cell'",'material_property_names':'kr_'+phase,
            'expression':f"'2*{argument}/kr_{phase}'"}
        materials['eg_transport_'+phase]={'type':'ReferenceEGBrinkmanTransport','prefix':'eg_'+phase,
            'density':'fracture_intrinsic_density_'+phase,'porosity':'eg_porosity',
            'phase_fraction':'fracture_'+('gas' if phase=='g' else 'water')+'_fraction',
            'relative_permeability':'kr_'+phase,'log_mobility_sensitivity':'log_sensitivity_'+phase,
            'negative_volume_flux':'fracture_volume_gradient_'+phase,'viscosity':1,'permeability':1}
        integrals['outlet_'+phase]={'type':'ReferenceEGReservoirOutflow','boundary':'right',
            'negative_mass_flux':'fracture_mass_gradient_'+phase,'pressure':'fracture_pressure_'+phase,
            'mobility':'eg_'+phase+'_mobility','execute_on':"'INITIAL TIMESTEP_END'"}
        for row in ('pressure','saturation') if phase=='g' else ('pressure',):
            for variable in (row,row+'_cell'):
                bcs[f'outlet_{variable}_{phase}']={'type':'ADEGPhaseReservoirMassFlux','variable':variable,
                    'boundary':'right','negative_mass_flux':'fracture_mass_gradient_'+phase,
                    'pressure':'fracture_pressure_'+phase,'mobility':'eg_'+phase+'_mobility'}
            faces[row+'_'+phase]={'type':'ADEGPhaseMassFlux','variable':row+'_cell',
                'negative_mass_flux':'fracture_mass_gradient_'+phase,'pressure':'fracture_pressure_'+phase,
                'mobility':'eg_'+phase+'_mobility','penalty':4}
    integrals['entropy_spread']={'type':'ReferenceEGEntropySpread','saturation':'saturation',
        'saturation_enrichment':'saturation_cell','execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}
    user_objects={'entropy_jumps':{'type':'ReferenceEGFluxJumpIndicator','saturation':'saturation',
        'saturation_enrichment':'saturation_cell','negative_mass_flux':'fracture_mass_gradient_g',
        'density':'fracture_intrinsic_density_g','porosity':'eg_porosity','wave_speed':'eg_g_speed',
        'execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}}
    sensor={'type':'ReferenceEGEntropyViscosityAux','saturation':'saturation',
        'saturation_enrichment':'saturation_cell','negative_mass_flux':'fracture_mass_gradient_g',
        'density':'fracture_intrinsic_density_g','porosity':'eg_porosity',
        'reference_mass':'fracture_gas_reference_mass','wave_speed':'eg_g_speed',
        'entropy_spread':'entropy_spread','flux_jump_indicator':'entropy_jumps',
        'execute_on':"'INITIAL TIMESTEP_END'"}
    for name,quantity in (('entropy_viscosity','viscosity'),('entropy_residual','residual'),
                          ('linear_viscosity','linear_viscosity'),('transport_speed','wave_speed')):
        auxiliary[name]={'family':'MONOMIAL','order':'CONSTANT'}
        auxiliary_kernels[name]=dict(sensor,variable=name,quantity=quantity)
    for row in ('pressure','saturation'):
        kernels[row+'_entropy']={'type':'ADEGEntropyDiffusion','variable':row,
            'saturation':'saturation','viscosity':'entropy_viscosity','density':'fracture_intrinsic_density_g'}
        for variable in (row,row+'_cell'):
            faces[variable+'_entropy']={'type':'ADEGEntropyDiffusionFace','variable':variable,
                'saturation':'saturation','saturation_enrichment':'saturation_cell',
                'viscosity':'entropy_viscosity','density':'fracture_intrinsic_density_g','penalty':4}
    named = (
        ("Variables", variables), ("AuxVariables", auxiliary),
        ("AuxKernels", auxiliary_kernels), ("Functions", functions), ("Materials", materials), ("Kernels", kernels),
        ("DGKernels", faces), ("ScalarKernels", constraints), ("BCs", bcs),
        ("Dampers", {"saturation": {"type": "FracturePositivityDamper", "positive_variables": "''", "saturation": "saturation", "saturation_enrichment": "saturation_cell"}}),
        ("Postprocessors", integrals), ("UserObjects",user_objects),
    )
    edge = "EDGE3" if quadratic_flux else "EDGE2"
    parts = [f"[Mesh]\n  type = GeneratedMesh\n  dim = 1\n  nx = {cells}\n  elem_type = {edge}\n[]\n"]
    parts.extend(section(name, [block(key, options) for key, options in entries.items()])
                 for name, entries in named)
    parts += [f"""[Executioner]
  type = Transient
  solve_type = NEWTON
  scheme = implicit-euler
  nl_rel_tol = 1e-10
  nl_abs_tol = 1e-11
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  end_time = {end}
  dt = {timestep}
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  exodus = true
  csv = true
  sync_times = '0.5 1'
[]
"""]
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cells", type=int, required=True)
    parser.add_argument("--end", type=float, default=1)
    parser.add_argument("--step", type=float)
    parser.add_argument("--quadratic-flux", action="store_true",default=True)
    parser.add_argument("--saturation-diffusion", type=float, default=0,
                        help="Numerical diffusivity divided by the mesh spacing.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.cells < 2 or args.end <= 0 or args.saturation_diffusion < 0 or (args.step is not None and args.step <= 0):
        parser.error("Use at least two cells and positive times.")
    args.output.write_text(deck(args.cells, args.end, args.step or 0.2 / args.cells,
                                args.quadratic_flux, args.saturation_diffusion))


if __name__ == "__main__":
    main()
