"""Assemble the two mobile phase EG fluxes of eq:active-eg-paired-rows."""


def add_phase_entropy(materials, aux, auxkernels, users, post, kernels, faces,
                      *, pressure='pw', saturation='sg', porosity='eg_porosity',
                      block=None, sources=None):
    domain = {'block': block} if block else {}
    field = dict(domain, saturation=saturation, saturation_enrichment='saturation_cell')
    accepted = "'INITIAL TIMESTEP_END'"
    constant = dict(domain, family='MONOMIAL', order='CONSTANT')
    # E(1-S)=E(S), |E'(1-S)|=|E'(S)|, and both face jumps have equal magnitude.
    post['entropy_spread'] = dict(field, type='ReferenceEGEntropySpread',
                                  execute_on=accepted, force_preaux='true')
    for phase, kind in [('g', 'gas'), ('w', 'water')]:
        jumps = 'entropy_jumps_' + phase
        transport = dict(field, negative_mass_flux='fracture_mass_gradient_' + phase,
                         density='fracture_intrinsic_density_' + phase, porosity=porosity,
                         wave_speed='eg_' + phase + '_speed', execute_on=accepted)
        users[jumps] = dict(transport, type='ReferenceEGFluxJumpIndicator', force_preaux='true')
        detector = dict(transport, type='ReferenceEGEntropyViscosityAux',
                        reference_mass='fracture_' + kind + '_reference_mass',
                        entropy_spread='entropy_spread', flux_jump_indicator=jumps)
        detector.update((sources or {}).get(phase, {}))
        diagnostics = {'entropy_viscosity_' + phase: 'viscosity'}
        # The original gas diagnostic names are used by the saved-field readers.
        suffix = '' if phase == 'g' else '_w'
        for name, quantity in [('entropy_residual', 'residual'), ('linear_viscosity', 'linear_viscosity'),
                               ('transport_speed', 'wave_speed')]:
            diagnostics[name + suffix] = quantity
        for name, quantity in diagnostics.items():
            aux[name] = constant.copy()
            auxkernels[name] = dict(detector, variable=name, quantity=quantity)

    aux['entropy_viscosity'] = constant.copy()
    auxkernels['entropy_viscosity'] = dict(domain, type='ParsedAux', variable='entropy_viscosity',
        coupled_variables="'entropy_viscosity_g entropy_viscosity_w'",
        expression="'max(entropy_viscosity_g,entropy_viscosity_w)'", execute_on=accepted)
    # Linearity in the density weight sums both phase operators, including their adjoints.
    density_difference = 'entropy_density_difference'
    materials[density_difference] = dict(domain, type='ADParsedMaterial', property_name=density_difference,
        material_property_names="'fracture_intrinsic_density_g fracture_intrinsic_density_w'",
        expression="'fracture_intrinsic_density_g-fracture_intrinsic_density_w'")
    for row, cell, density in [(pressure, 'pressure_cell', density_difference),
                               (saturation, 'saturation_cell', 'fracture_intrinsic_density_g')]:
        params = dict(domain, saturation=saturation, viscosity='entropy_viscosity', density=density)
        kernels[row + '_entropy'] = dict(params, type='ADEGEntropyDiffusion', variable=row)
        for variable in (row, cell):
            faces[variable + '_entropy'] = dict(params, type='ADEGEntropyDiffusionFace', variable=variable,
                                                saturation_enrichment='saturation_cell', penalty=4)
