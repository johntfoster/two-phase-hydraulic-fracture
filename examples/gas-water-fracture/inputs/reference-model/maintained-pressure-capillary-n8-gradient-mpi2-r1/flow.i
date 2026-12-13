[Problem]
  type = FractureProblem
  recover_function_domain_errors = true
[]
[Mesh]
  [domain]
    type = GeneratedMeshGenerator
    dim = 2
    nx = 8
    ny = 8
    xmax = 6
    ymax = 6
    elem_type = QUAD9
  []
  [starter]
    type = BoundingBoxNodeSetGenerator
    input = domain
    new_boundary = starter
    bottom_left = '2 2.99999999 0'
    top_right = '4 3.00000001 0'
  []
[]
[Variables]
  [ux]
    order = SECOND
  []
  [uy]
    order = SECOND
  []
  [vgx]
    order = SECOND
  []
  [vgy]
    order = SECOND
  []
  [vwx]
    order = SECOND
  []
  [vwy]
    order = SECOND
  []
  [pw]
  []
  [pressure_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [sg]
    initial_condition = 0.25
  []
  [saturation_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [d]
  []
  [pressure_gauge]
    family = SCALAR
    order = FIRST
  []
  [saturation_gauge]
    family = SCALAR
    order = FIRST
  []
[]
[AuxVariables]
  [bounds_dummy]
  []
  [gas_mass_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [gas_fraction_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [water_mass_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [water_fraction_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [entropy_viscosity_g]
    family = MONOMIAL
    order = CONSTANT
  []
  [entropy_residual]
    family = MONOMIAL
    order = CONSTANT
  []
  [linear_viscosity]
    family = MONOMIAL
    order = CONSTANT
  []
  [transport_speed]
    family = MONOMIAL
    order = CONSTANT
  []
  [entropy_viscosity_w]
    family = MONOMIAL
    order = CONSTANT
  []
  [entropy_residual_w]
    family = MONOMIAL
    order = CONSTANT
  []
  [linear_viscosity_w]
    family = MONOMIAL
    order = CONSTANT
  []
  [transport_speed_w]
    family = MONOMIAL
    order = CONSTANT
  []
  [entropy_viscosity]
    family = MONOMIAL
    order = CONSTANT
  []
[]
[Functions]
  [starter]
    type = ParsedFunction
    expression = 'exp(-sqrt(max(abs(x-3)-1,0)^2+(y-3)^2)/0.1)'
  []
  [water_source]
    type = ParsedFunction
    expression = 'if(t>0.050000000100000004,0.01*(if(abs(x-3)<0.75 & abs(y-3)<0.75,1.5625*(1-((x-3)/0.75)^2)^2*(1-((y-3)/0.75)^2)^2,0)),0)'
  []
  [gas_source]
    type = ParsedFunction
    expression = 'if(t>0.050000000100000004,0.0*(if(abs(x-3)<0.75 & abs(y-3)<0.75,1.5625*(1-((x-3)/0.75)^2)^2*(1-((y-3)/0.75)^2)^2,0)),0)'
  []
[]
[ICs]
  [ux]
    type = SolutionIC
    variable = ux
    solution_uo = prepared_fields
    from_variable = ux
    from_subdomains = '0'
    block = '0'
  []
  [uy]
    type = SolutionIC
    variable = uy
    solution_uo = prepared_fields
    from_variable = uy
    from_subdomains = '0'
    block = '0'
  []
  [d]
    type = SolutionIC
    variable = d
    solution_uo = prepared_fields
    from_variable = d
    from_subdomains = '0'
    block = '0'
  []
  [ux_boundary]
    type = ConstantIC
    variable = ux
    boundary = 'left right top bottom'
    value = 0
  []
  [uy_boundary]
    type = ConstantIC
    variable = uy
    boundary = 'left right top bottom'
    value = 0
  []
  [d_starter]
    type = ConstantIC
    variable = d
    boundary = starter
    value = 1
  []
[]
[Materials]
  [active]
    type = ADReferenceDamageEnergy
    displacements = 'ux uy'
    damage = d
    pressure_w = pw
    pressure_enrichment = pressure_cell
    gas_saturation = sg
    G = 1.0
    K = 2.5
    K_s = 25.0
    reference_fraction = 0.8
    reference_density = '2.6 0.0012 1.0'
    fluid_bulk = '8.333333333333333e-05 1.8333333333333333'
    toughness = 8.333333333333334e-06
    length = 0.1
    degradation_shape = 1.01
    capillary_curvature = 8.333333333333333e-05
    saturation_enrichment = saturation_cell
    capillary_offset = 0.0
    beta_s = 0.04
    compute_fraction_gradients = false
  []
  [flow_g]
    type = ADFractureFluidBalance
    phase = g
    velocity = 'vgx vgy'
    solid_velocity = 'ux uy'
    damage = d
    mass_property = fracture_gas_reference_mass
    fraction_property = fracture_gas_fraction
    pressure_property = fracture_pressure_g
    viscosity = 1.5e-12
    permeability = 1e-08
    relative_volume_flux_form = false
    include_inertia = false
    solid_velocity_from_displacement = true
    relative_permeability = relative_k_g
    pressure_gradient_property = intrinsic_pressure_gradient_g
  []
  [relative_k_g]
    type = ADParsedMaterial
    property_name = relative_k_g
    material_property_names = 'fracture_gas_fraction fracture_water_fraction'
    expression = '(fracture_gas_fraction/(fracture_gas_fraction+fracture_water_fraction))^2+1e-4'
  []
  [flow_w]
    type = ADFractureFluidBalance
    phase = w
    velocity = 'vwx vwy'
    solid_velocity = 'ux uy'
    damage = d
    mass_property = fracture_water_reference_mass
    fraction_property = fracture_water_fraction
    pressure_property = fracture_pressure_w
    viscosity = 8.333333333333333e-11
    permeability = 1e-08
    relative_volume_flux_form = false
    include_inertia = false
    solid_velocity_from_displacement = true
    relative_permeability = relative_k_w
    pressure_gradient_property = intrinsic_pressure_gradient_w
  []
  [relative_k_w]
    type = ADParsedMaterial
    property_name = relative_k_w
    material_property_names = 'fracture_gas_fraction fracture_water_fraction'
    expression = '(fracture_water_fraction/(fracture_gas_fraction+fracture_water_fraction))^2+1e-4'
  []
  [eg_porosity]
    type = ADParsedMaterial
    property_name = eg_porosity
    material_property_names = 'fracture_gas_fraction fracture_water_fraction'
    expression = 'fracture_gas_fraction+fracture_water_fraction'
  []
  [eg_sensitivity_g]
    type = ADParsedMaterial
    property_name = eg_sensitivity_g
    material_property_names = 'fracture_gas_fraction eg_porosity relative_k_g'
    expression = '2*fracture_gas_fraction/(eg_porosity*relative_k_g)'
  []
  [eg_transport_g]
    type = ReferenceEGBrinkmanTransport
    prefix = eg_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    phase_fraction = fracture_gas_fraction
    relative_permeability = relative_k_g
    log_mobility_sensitivity = eg_sensitivity_g
    negative_volume_flux = fracture_volume_gradient_g
    viscosity = 1.5e-12
    permeability = 1e-08
  []
  [source_g]
    type = ADGenericFunctionMaterial
    prop_names = reference_mass_source_g
    prop_values = gas_source
  []
  [eg_sensitivity_w]
    type = ADParsedMaterial
    property_name = eg_sensitivity_w
    material_property_names = 'fracture_water_fraction eg_porosity relative_k_w'
    expression = '2*fracture_water_fraction/(eg_porosity*relative_k_w)'
  []
  [eg_transport_w]
    type = ReferenceEGBrinkmanTransport
    prefix = eg_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    phase_fraction = fracture_water_fraction
    relative_permeability = relative_k_w
    log_mobility_sensitivity = eg_sensitivity_w
    negative_volume_flux = fracture_volume_gradient_w
    viscosity = 8.333333333333333e-11
    permeability = 1e-08
  []
  [source_w]
    type = ADGenericFunctionMaterial
    prop_names = reference_mass_source_w
    prop_values = water_source
  []
  [entropy_density_difference]
    type = ADParsedMaterial
    property_name = entropy_density_difference
    material_property_names = 'fracture_intrinsic_density_g fracture_intrinsic_density_w'
    expression = 'fracture_intrinsic_density_g-fracture_intrinsic_density_w'
  []
  [eg_pressure_enrichment_w]
    type = ADParsedMaterial
    property_name = eg_pressure_enrichment_w
    coupled_variables = 'pressure_cell'
    expression = 'pressure_cell'
  []
  [eg_pressure_enrichment_g]
    type = ADParsedMaterial
    property_name = eg_pressure_enrichment_g
    coupled_variables = 'pressure_cell saturation_cell'
    expression = 'pressure_cell+(8.3333333333333331e-05)*saturation_cell'
  []
  [intrinsic_pressure_gradient_g]
    type = ADFracturePhasePressureGradient
    phase = g
    property_name = intrinsic_pressure_gradient_g
    capillary_curvature = 8.333333333333333e-05
    pressure_w = pw
    pressure_enrichment = pressure_cell
    gas_saturation = sg
    saturation_enrichment = saturation_cell
  []
  [intrinsic_pressure_gradient_w]
    type = ADFracturePhasePressureGradient
    phase = w
    property_name = intrinsic_pressure_gradient_w
    capillary_curvature = 8.333333333333333e-05
    pressure_w = pw
    pressure_enrichment = pressure_cell
    gas_saturation = sg
    saturation_enrichment = saturation_cell
  []
[]
[AuxKernels]
  [gas_mass_cell]
    type = ADMaterialRealAux
    variable = gas_mass_cell
    property = fracture_gas_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [gas_fraction_cell]
    type = ADMaterialRealAux
    variable = gas_fraction_cell
    property = fracture_gas_fraction
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [water_mass_cell]
    type = ADMaterialRealAux
    variable = water_mass_cell
    property = fracture_water_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [water_fraction_cell]
    type = ADMaterialRealAux
    variable = water_fraction_cell
    property = fracture_water_fraction
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [entropy_viscosity_g]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    wave_speed = eg_g_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_gas_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_g
    reference_mass_source = reference_mass_source_g
    variable = entropy_viscosity_g
    quantity = viscosity
  []
  [entropy_residual]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    wave_speed = eg_g_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_gas_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_g
    reference_mass_source = reference_mass_source_g
    variable = entropy_residual
    quantity = residual
  []
  [linear_viscosity]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    wave_speed = eg_g_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_gas_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_g
    reference_mass_source = reference_mass_source_g
    variable = linear_viscosity
    quantity = linear_viscosity
  []
  [transport_speed]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    wave_speed = eg_g_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_gas_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_g
    reference_mass_source = reference_mass_source_g
    variable = transport_speed
    quantity = wave_speed
  []
  [entropy_viscosity_w]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    wave_speed = eg_w_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_water_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_w
    reference_mass_source = reference_mass_source_w
    variable = entropy_viscosity_w
    quantity = viscosity
  []
  [entropy_residual_w]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    wave_speed = eg_w_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_water_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_w
    reference_mass_source = reference_mass_source_w
    variable = entropy_residual_w
    quantity = residual
  []
  [linear_viscosity_w]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    wave_speed = eg_w_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_water_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_w
    reference_mass_source = reference_mass_source_w
    variable = linear_viscosity_w
    quantity = linear_viscosity
  []
  [transport_speed_w]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    wave_speed = eg_w_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGEntropyViscosityAux
    reference_mass = fracture_water_reference_mass
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps_w
    reference_mass_source = reference_mass_source_w
    variable = transport_speed_w
    quantity = wave_speed
  []
  [entropy_viscosity]
    type = ParsedAux
    variable = entropy_viscosity
    coupled_variables = 'entropy_viscosity_g entropy_viscosity_w'
    expression = 'max(entropy_viscosity_g,entropy_viscosity_w)'
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[UserObjects]
  [entropy_jumps_g]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    wave_speed = eg_g_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGFluxJumpIndicator
    force_preaux = true
  []
  [entropy_jumps_w]
    saturation = sg
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    wave_speed = eg_w_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGFluxJumpIndicator
    force_preaux = true
  []
  [prepared_fields]
    type = SolutionUserObject
    mesh = /home/jfoster/projects/research/reactive_transport/four-phase-compressible-fracture/build/reference-model/maintained-pressure-capillary-n8-original-r1-prepare.e
    system_variables = 'ux uy d'
    timestep = LATEST
    nodal_variable_order = SECOND
  []
[]
[Kernels]
  [aggregate_vsx]
    type = ADFractureMixtureMomentum
    variable = ux
    component = 0
    include_inertia = false
    fluid_phases = 'g w'
  []
  [aggregate_vsy]
    type = ADFractureMixtureMomentum
    variable = uy
    component = 1
    include_inertia = false
    fluid_phases = 'g w'
  []
  [damage]
    type = ADFractureWeakBalance
    variable = d
    local = fracture_damage_force
    gradient = fracture_microstress
    rate_coefficient = 8.333333333333334e-08
    rate_weight = fracture_J
  []
  [vgx]
    type = ADFractureWeakBalance
    variable = vgx
    local = fracture_momentum_local_g_0
    gradient = fracture_momentum_gradient_g_0
  []
  [vgy]
    type = ADFractureWeakBalance
    variable = vgy
    local = fracture_momentum_local_g_1
    gradient = fracture_momentum_gradient_g_1
  []
  [pw_g]
    type = ADFractureWeakBalance
    variable = pw
    local = fracture_gas_mass_rate
  []
  [pressure_cell_g]
    type = ADFractureWeakBalance
    variable = pressure_cell
    local = fracture_gas_mass_rate
  []
  [flux_pw_g]
    type = ADFractureWeakBalance
    variable = pw
    gradient = fracture_mass_gradient_g
  []
  [sg_g]
    type = ADFractureWeakBalance
    variable = sg
    local = fracture_gas_mass_rate
  []
  [saturation_cell_g]
    type = ADFractureWeakBalance
    variable = saturation_cell
    local = fracture_gas_mass_rate
  []
  [flux_sg_g]
    type = ADFractureWeakBalance
    variable = sg
    gradient = fracture_mass_gradient_g
  []
  [vwx]
    type = ADFractureWeakBalance
    variable = vwx
    local = fracture_momentum_local_w_0
    gradient = fracture_momentum_gradient_w_0
  []
  [vwy]
    type = ADFractureWeakBalance
    variable = vwy
    local = fracture_momentum_local_w_1
    gradient = fracture_momentum_gradient_w_1
  []
  [pw_w]
    type = ADFractureWeakBalance
    variable = pw
    local = fracture_water_mass_rate
  []
  [pressure_cell_w]
    type = ADFractureWeakBalance
    variable = pressure_cell
    local = fracture_water_mass_rate
  []
  [flux_pw_w]
    type = ADFractureWeakBalance
    variable = pw
    gradient = fracture_mass_gradient_w
  []
  [pressure_gauge]
    type = ScalarLagrangeMultiplier
    variable = pressure_cell
    lambda = pressure_gauge
  []
  [saturation_gauge]
    type = ScalarLagrangeMultiplier
    variable = saturation_cell
    lambda = saturation_gauge
  []
  [source_pw_g]
    type = ADBodyForce
    variable = pw
    function = gas_source
  []
  [source_pressure_cell_g]
    type = ADBodyForce
    variable = pressure_cell
    function = gas_source
  []
  [source_sg_g]
    type = ADBodyForce
    variable = sg
    function = gas_source
  []
  [source_saturation_cell_g]
    type = ADBodyForce
    variable = saturation_cell
    function = gas_source
  []
  [source_pw_w]
    type = ADBodyForce
    variable = pw
    function = water_source
  []
  [source_pressure_cell_w]
    type = ADBodyForce
    variable = pressure_cell
    function = water_source
  []
  [pw_entropy]
    saturation = sg
    viscosity = entropy_viscosity
    density = entropy_density_difference
    type = ADEGEntropyDiffusion
    variable = pw
  []
  [sg_entropy]
    saturation = sg
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    type = ADEGEntropyDiffusion
    variable = sg
  []
[]
[DGKernels]
  [pressure_vgx]
    type = ADFracturePressureJumpFace
    variable = vgx
    component = 0
    pressure = eg_pressure_enrichment_g
    fraction = fracture_gas_fraction
  []
  [pressure_vgy]
    type = ADFracturePressureJumpFace
    variable = vgy
    component = 1
    pressure = eg_pressure_enrichment_g
    fraction = fracture_gas_fraction
  []
  [mass_pw_g]
    type = ADEGPhaseMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_g
    pressure = eg_pressure_enrichment_g
    mobility = eg_g_mobility
  []
  [mass_sg_g]
    type = ADEGPhaseMassFlux
    variable = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    pressure = eg_pressure_enrichment_g
    mobility = eg_g_mobility
  []
  [pressure_vwx]
    type = ADFracturePressureJumpFace
    variable = vwx
    component = 0
    pressure = eg_pressure_enrichment_w
    fraction = fracture_water_fraction
  []
  [pressure_vwy]
    type = ADFracturePressureJumpFace
    variable = vwy
    component = 1
    pressure = eg_pressure_enrichment_w
    fraction = fracture_water_fraction
  []
  [mass_pw_w]
    type = ADEGPhaseMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_w
    pressure = eg_pressure_enrichment_w
    mobility = eg_w_mobility
  []
  [pw_entropy]
    saturation = sg
    viscosity = entropy_viscosity
    density = entropy_density_difference
    type = ADEGEntropyDiffusionFace
    variable = pw
    saturation_enrichment = saturation_cell
    penalty = 4
  []
  [pressure_cell_entropy]
    saturation = sg
    viscosity = entropy_viscosity
    density = entropy_density_difference
    type = ADEGEntropyDiffusionFace
    variable = pressure_cell
    saturation_enrichment = saturation_cell
    penalty = 4
  []
  [sg_entropy]
    saturation = sg
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    type = ADEGEntropyDiffusionFace
    variable = sg
    saturation_enrichment = saturation_cell
    penalty = 4
  []
  [saturation_cell_entropy]
    saturation = sg
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    type = ADEGEntropyDiffusionFace
    variable = saturation_cell
    saturation_enrichment = saturation_cell
    penalty = 4
  []
[]
[ScalarKernels]
  [pressure_gauge]
    type = AverageValueConstraint
    variable = pressure_gauge
    pp_name = integral_pressure_cell
    value = 0
  []
  [saturation_gauge]
    type = AverageValueConstraint
    variable = saturation_gauge
    pp_name = integral_saturation_cell
    value = 0
  []
[]
[BCs]
  [starter]
    type = DirichletBC
    variable = d
    boundary = starter
    value = 1
  []
  [ux]
    type = DirichletBC
    variable = ux
    boundary = 'left right top bottom'
    value = 0
  []
  [uy]
    type = DirichletBC
    variable = uy
    boundary = 'left right top bottom'
    value = 0
  []
  [vgx]
    type = DirichletBC
    variable = vgx
    boundary = 'left right top bottom'
    value = 0
  []
  [vgy]
    type = DirichletBC
    variable = vgy
    boundary = 'left right top bottom'
    value = 0
  []
  [vwx]
    type = DirichletBC
    variable = vwx
    boundary = 'left right top bottom'
    value = 0
  []
  [vwy]
    type = DirichletBC
    variable = vwy
    boundary = 'left right top bottom'
    value = 0
  []
  [intrinsic_pressure_exterior_vgx]
    type = ADFracturePressureExteriorWork
    variable = vgx
    component = 0
    pressure = fracture_pressure_g
    fraction = fracture_gas_fraction
    boundary = 'left right top bottom'
  []
  [intrinsic_pressure_exterior_vgy]
    type = ADFracturePressureExteriorWork
    variable = vgy
    component = 1
    pressure = fracture_pressure_g
    fraction = fracture_gas_fraction
    boundary = 'left right top bottom'
  []
  [intrinsic_pressure_exterior_vwx]
    type = ADFracturePressureExteriorWork
    variable = vwx
    component = 0
    pressure = fracture_pressure_w
    fraction = fracture_water_fraction
    boundary = 'left right top bottom'
  []
  [intrinsic_pressure_exterior_vwy]
    type = ADFracturePressureExteriorWork
    variable = vwy
    component = 1
    pressure = fracture_pressure_w
    fraction = fracture_water_fraction
    boundary = 'left right top bottom'
  []
[]
[Bounds]
  [lower]
    type = VariableOldValueBounds
    variable = bounds_dummy
    bounded_variable = d
    bound_type = lower
  []
  [upper]
    type = ConstantBounds
    variable = bounds_dummy
    bounded_variable = d
    bound_type = upper
    bound_value = 1
  []
[]
[Postprocessors]
  [mass_g]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_gas_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [mass_w]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_water_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [integral_pressure_cell]
    type = ElementIntegralVariablePostprocessor
    variable = pressure_cell
    execute_on = 'INITIAL LINEAR TIMESTEP_END'
  []
  [integral_saturation_cell]
    type = ElementIntegralVariablePostprocessor
    variable = saturation_cell
    execute_on = 'INITIAL LINEAR TIMESTEP_END'
  []
  [pressure]
    type = ADElementAverageMaterialProperty
    mat_prop = fracture_pressure_w
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [gas_fraction]
    type = ADElementAverageMaterialProperty
    mat_prop = fracture_gas_fraction
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [energy]
    type = ADElementAverageMaterialProperty
    mat_prop = fracture_reference_energy
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [opening_lip]
    type = PointValue
    variable = uy
    point = '3 3.5 0'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tip_damage]
    type = PointValue
    variable = d
    point = '4.5 3 0'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [entropy_spread]
    saturation = sg
    saturation_enrichment = saturation_cell
    type = ReferenceEGEntropySpread
    execute_on = 'INITIAL TIMESTEP_END'
    force_preaux = true
  []
  [nonlinear_iterations]
    type = NumNonlinearIterations
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [linear_iterations]
    type = NumLinearIterations
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[Executioner]
  petsc_options = '-snes_linesearch_monitor'
  automatic_scaling = true
  compute_scaling_once = false
  off_diagonals_in_auto_scaling = true
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = 0.05
  dtmin = 0.000390625
  end_time = 0.2
  nl_abs_tol = 1e-13
  nl_rel_tol = 1e-13
  nl_max_its = 30
  [Quadrature]
    order = SEVENTH
  []
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'vinewtonrsls preonly lu mumps'
[]
[Outputs]
  checkpoint = true
  csv = true
  exodus = true
[]
