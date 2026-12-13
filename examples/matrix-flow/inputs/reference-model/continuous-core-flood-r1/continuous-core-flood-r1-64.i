[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 64
  elem_type = EDGE3
[]

[Variables]
  [trace_potential]
    family = MONOMIAL
    order = CONSTANT
  []
  [potential_gauge]
    family = SCALAR
    order = FIRST
  []
  [pressure]
  []
  [pressure_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [saturation]
    initial_condition = 0.1
  []
  [saturation_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [qg]
    order = SECOND
  []
  [qw]
    order = SECOND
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
  [zero]
    initial_condition = 0
  []
  [disp]
    order = SECOND
    initial_condition = 0
  []
  [gas_mass_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [water_mass_cell]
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

[AuxKernels]
  [gas_mass_cell]
    type = ADMaterialRealAux
    variable = gas_mass_cell
    property = fracture_gas_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [water_mass_cell]
    type = ADMaterialRealAux
    variable = water_mass_cell
    property = fracture_water_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [entropy_viscosity_g]
    saturation = saturation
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
    variable = entropy_viscosity_g
    quantity = viscosity
  []
  [entropy_residual]
    saturation = saturation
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
    variable = entropy_residual
    quantity = residual
  []
  [linear_viscosity]
    saturation = saturation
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
    variable = linear_viscosity
    quantity = linear_viscosity
  []
  [transport_speed]
    saturation = saturation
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
    variable = transport_speed
    quantity = wave_speed
  []
  [entropy_viscosity_w]
    saturation = saturation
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
    variable = entropy_viscosity_w
    quantity = viscosity
  []
  [entropy_residual_w]
    saturation = saturation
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
    variable = entropy_residual_w
    quantity = residual
  []
  [linear_viscosity_w]
    saturation = saturation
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
    variable = linear_viscosity_w
    quantity = linear_viscosity
  []
  [transport_speed_w]
    saturation = saturation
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

[Functions]
  [inlet_g]
    type = ConstantFunction
    value = 0.246921482565228
  []
  [inlet_w]
    type = ConstantFunction
    value = 0.003078517434771999
  []
[]

[Materials]
  [zero_trace_flux]
    type = ADGenericConstantVectorMaterial
    prop_names = trace_zero
    prop_values = '0 0 0'
  []
  [unit_trace_weight]
    type = ADGenericConstantRankTwoTensor
    tensor_name = trace_weight
    tensor_values = '1 0 0 0 1 0 0 0 1'
  []
  [saturation_cell_for_trace]
    type = ADParsedMaterial
    property_name = saturation_cell_for_trace
    coupled_variables = saturation_cell
    expression = saturation_cell
  []
  [trace_potential_for_trace]
    type = ADParsedMaterial
    property_name = trace_potential_for_trace
    coupled_variables = trace_potential
    expression = trace_potential
  []
  [active_energy]
    type = ADReferenceDamageEnergy
    beta_s = 1e-14
    displacements = disp
    damage = zero
    pressure_w = pressure
    pressure_enrichment = pressure_cell
    gas_saturation = saturation
    saturation_enrichment = saturation_cell
    G = '.75'
    K = '1.5'
    K_s = '1e14'
    reference_fraction = '.75'
    reference_density = '2 1 1'
    fluid_bulk = '0 0'
    toughness = '.048'
    length = '.6'
    degradation_shape = '1.01'
  []
  [relative_permeability_g]
    type = ADParsedMaterial
    property_name = kr_g
    coupled_variables = 'saturation saturation_cell'
    expression = '(saturation+saturation_cell)^2+0.0001'
  []
  [momentum_g]
    type = ADFractureFluidBalance
    phase = g
    velocity = qg
    solid_velocity = zero
    damage = zero
    mass_property = fracture_gas_reference_mass
    fraction_property = fracture_gas_fraction
    fraction_gradient_property = fracture_gas_fraction_gradient
    pressure_property = fracture_pressure_g
    viscosity = 1
    permeability = 1
    relative_permeability = kr_g
    relative_volume_flux_form = true
    include_inertia = false
  []
  [relative_permeability_w]
    type = ADParsedMaterial
    property_name = kr_w
    coupled_variables = 'saturation saturation_cell'
    expression = '(1-saturation-saturation_cell)^2+0.0001'
  []
  [momentum_w]
    type = ADFractureFluidBalance
    phase = w
    velocity = qw
    solid_velocity = zero
    damage = zero
    mass_property = fracture_water_reference_mass
    fraction_property = fracture_water_fraction
    fraction_gradient_property = fracture_water_fraction_gradient
    pressure_property = fracture_pressure_w
    viscosity = 1
    permeability = 1
    relative_permeability = kr_w
    relative_volume_flux_form = true
    include_inertia = false
  []
  [eg_porosity]
    type = ADParsedMaterial
    property_name = eg_porosity
    material_property_names = 'fracture_gas_fraction fracture_water_fraction'
    expression = 'fracture_gas_fraction+fracture_water_fraction'
  []
  [log_sensitivity_g]
    type = ADParsedMaterial
    property_name = log_sensitivity_g
    coupled_variables = 'saturation saturation_cell'
    material_property_names = kr_g
    expression = '2*(saturation+saturation_cell)/kr_g'
  []
  [eg_transport_g]
    type = ReferenceEGBrinkmanTransport
    prefix = eg_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    phase_fraction = fracture_gas_fraction
    relative_permeability = kr_g
    log_mobility_sensitivity = log_sensitivity_g
    negative_volume_flux = fracture_volume_gradient_g
    viscosity = 1
    permeability = 1
  []
  [log_sensitivity_w]
    type = ADParsedMaterial
    property_name = log_sensitivity_w
    coupled_variables = 'saturation saturation_cell'
    material_property_names = kr_w
    expression = '2*(1-saturation-saturation_cell)/kr_w'
  []
  [eg_transport_w]
    type = ReferenceEGBrinkmanTransport
    prefix = eg_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    phase_fraction = fracture_water_fraction
    relative_permeability = kr_w
    log_mobility_sensitivity = log_sensitivity_w
    negative_volume_flux = fracture_volume_gradient_w
    viscosity = 1
    permeability = 1
  []
  [entropy_density_difference]
    type = ADParsedMaterial
    property_name = entropy_density_difference
    material_property_names = 'fracture_intrinsic_density_g fracture_intrinsic_density_w'
    expression = 'fracture_intrinsic_density_g-fracture_intrinsic_density_w'
  []
  [eg_pressure_enrichment]
    type = ADParsedMaterial
    property_name = eg_pressure_enrichment
    coupled_variables = pressure_cell
    expression = pressure_cell
  []
[]

[Kernels]
  [trace_potential_gauge]
    type = ScalarLagrangeMultiplier
    variable = trace_potential
    lambda = potential_gauge
  []
  [momentum_g]
    type = ADFractureWeakBalance
    variable = qg
    local = fracture_momentum_local_g_0
    gradient = fracture_momentum_gradient_g_0
  []
  [pressure_g]
    type = ADFractureWeakBalance
    variable = pressure
    gradient = fracture_mass_gradient_g
  []
  [saturation_g]
    type = ADFractureWeakBalance
    variable = saturation
    gradient = fracture_mass_gradient_g
  []
  [momentum_w]
    type = ADFractureWeakBalance
    variable = qw
    local = fracture_momentum_local_w_0
    gradient = fracture_momentum_gradient_w_0
  []
  [pressure_w]
    type = ADFractureWeakBalance
    variable = pressure
    gradient = fracture_mass_gradient_w
  []
  [storage_pressure_gas]
    type = ADFractureWeakBalance
    variable = pressure
    local = fracture_gas_mass_rate
  []
  [storage_pressure_cell_gas]
    type = ADFractureWeakBalance
    variable = pressure_cell
    local = fracture_gas_mass_rate
  []
  [storage_saturation_gas]
    type = ADFractureWeakBalance
    variable = saturation
    local = fracture_gas_mass_rate
  []
  [storage_saturation_cell_gas]
    type = ADFractureWeakBalance
    variable = saturation_cell
    local = fracture_gas_mass_rate
  []
  [storage_pressure_water]
    type = ADFractureWeakBalance
    variable = pressure
    local = fracture_water_mass_rate
  []
  [storage_pressure_cell_water]
    type = ADFractureWeakBalance
    variable = pressure_cell
    local = fracture_water_mass_rate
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
  [pressure_entropy]
    saturation = saturation
    viscosity = entropy_viscosity
    density = entropy_density_difference
    type = ADEGEntropyDiffusion
    variable = pressure
  []
  [saturation_entropy]
    saturation = saturation
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    type = ADEGEntropyDiffusion
    variable = saturation
  []
[]

[DGKernels]
  [trace_potential_trace_constraint]
    type = ADEGPhaseMassFlux
    variable = trace_potential
    negative_mass_flux = trace_zero
    pressure = saturation_cell_for_trace
    mobility = trace_weight
    penalty = 1
  []
  [saturation_cell_trace_constraint]
    type = ADEGPhaseMassFlux
    variable = saturation_cell
    negative_mass_flux = trace_zero
    pressure = trace_potential_for_trace
    mobility = trace_weight
    penalty = 1
  []
  [pressure_g]
    type = ADEGPhaseMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_g
    pressure = eg_pressure_enrichment
    mobility = eg_g_mobility
    penalty = 4
  []
  [saturation_g]
    type = ADEGPhaseMassFlux
    variable = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    pressure = eg_pressure_enrichment
    mobility = eg_g_mobility
    penalty = 4
  []
  [pressure_w]
    type = ADEGPhaseMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_w
    pressure = eg_pressure_enrichment
    mobility = eg_w_mobility
    penalty = 4
  []
  [pressure_entropy]
    saturation = saturation
    viscosity = entropy_viscosity
    density = entropy_density_difference
    type = ADEGEntropyDiffusionFace
    variable = pressure
    saturation_enrichment = saturation_cell
    penalty = 4
  []
  [pressure_cell_entropy]
    saturation = saturation
    viscosity = entropy_viscosity
    density = entropy_density_difference
    type = ADEGEntropyDiffusionFace
    variable = pressure_cell
    saturation_enrichment = saturation_cell
    penalty = 4
  []
  [saturation_entropy]
    saturation = saturation
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    type = ADEGEntropyDiffusionFace
    variable = saturation
    saturation_enrichment = saturation_cell
    penalty = 4
  []
  [saturation_cell_entropy]
    saturation = saturation
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    type = ADEGEntropyDiffusionFace
    variable = saturation_cell
    saturation_enrichment = saturation_cell
    penalty = 4
  []
[]

[ScalarKernels]
  [potential_gauge]
    type = AverageValueConstraint
    variable = potential_gauge
    pp_name = integral_trace_potential
    value = 0
  []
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
  [inlet_momentum_g]
    type = DirichletBC
    variable = qg
    boundary = left
    value = 0.246921482565228
  []
  [inlet_pressure_g]
    type = ADFunctionNeumannBC
    variable = pressure
    boundary = left
    function = inlet_g
  []
  [outlet_pressure_g]
    type = ADEGPhaseReservoirMassFlux
    variable = pressure
    boundary = right
    negative_mass_flux = fracture_mass_gradient_g
    pressure = fracture_pressure_g
    mobility = eg_g_mobility
  []
  [inlet_pressure_cell_g]
    type = ADFunctionNeumannBC
    variable = pressure_cell
    boundary = left
    function = inlet_g
  []
  [outlet_pressure_cell_g]
    type = ADEGPhaseReservoirMassFlux
    variable = pressure_cell
    boundary = right
    negative_mass_flux = fracture_mass_gradient_g
    pressure = fracture_pressure_g
    mobility = eg_g_mobility
  []
  [inlet_saturation_g]
    type = ADFunctionNeumannBC
    variable = saturation
    boundary = left
    function = inlet_g
  []
  [outlet_saturation_g]
    type = ADEGPhaseReservoirMassFlux
    variable = saturation
    boundary = right
    negative_mass_flux = fracture_mass_gradient_g
    pressure = fracture_pressure_g
    mobility = eg_g_mobility
  []
  [inlet_saturation_cell_g]
    type = ADFunctionNeumannBC
    variable = saturation_cell
    boundary = left
    function = inlet_g
  []
  [outlet_saturation_cell_g]
    type = ADEGPhaseReservoirMassFlux
    variable = saturation_cell
    boundary = right
    negative_mass_flux = fracture_mass_gradient_g
    pressure = fracture_pressure_g
    mobility = eg_g_mobility
  []
  [inlet_momentum_w]
    type = DirichletBC
    variable = qw
    boundary = left
    value = 0.003078517434771999
  []
  [inlet_pressure_w]
    type = ADFunctionNeumannBC
    variable = pressure
    boundary = left
    function = inlet_w
  []
  [outlet_pressure_w]
    type = ADEGPhaseReservoirMassFlux
    variable = pressure
    boundary = right
    negative_mass_flux = fracture_mass_gradient_w
    pressure = fracture_pressure_w
    mobility = eg_w_mobility
  []
  [inlet_pressure_cell_w]
    type = ADFunctionNeumannBC
    variable = pressure_cell
    boundary = left
    function = inlet_w
  []
  [outlet_pressure_cell_w]
    type = ADEGPhaseReservoirMassFlux
    variable = pressure_cell
    boundary = right
    negative_mass_flux = fracture_mass_gradient_w
    pressure = fracture_pressure_w
    mobility = eg_w_mobility
  []
[]

[Dampers]
  [saturation]
    type = FracturePositivityDamper
    positive_variables = ''
    saturation = saturation
    saturation_enrichment = saturation_cell
  []
[]

[Postprocessors]
  [integral_trace_potential]
    type = ElementIntegralVariablePostprocessor
    variable = trace_potential
    execute_on = 'INITIAL LINEAR TIMESTEP_END'
  []
  [outlet_g]
    type = ReferenceEGReservoirOutflow
    boundary = right
    negative_mass_flux = fracture_mass_gradient_g
    pressure = fracture_pressure_g
    mobility = eg_g_mobility
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [outlet_w]
    type = ReferenceEGReservoirOutflow
    boundary = right
    negative_mass_flux = fracture_mass_gradient_w
    pressure = fracture_pressure_w
    mobility = eg_w_mobility
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [mass_gas]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_gas_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [mass_water]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_water_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [integral_saturation]
    type = ElementIntegralVariablePostprocessor
    variable = saturation
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [integral_saturation_cell]
    type = ElementIntegralVariablePostprocessor
    variable = saturation_cell
    execute_on = 'INITIAL LINEAR TIMESTEP_END'
  []
  [integral_pressure_cell]
    type = ElementIntegralVariablePostprocessor
    variable = pressure_cell
    execute_on = 'INITIAL LINEAR TIMESTEP_END'
  []
  [inlet_pressure]
    type = ADSideAverageMaterialProperty
    property = fracture_pressure_w
    boundary = left
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [entropy_spread]
    saturation = saturation
    saturation_enrichment = saturation_cell
    type = ReferenceEGEntropySpread
    execute_on = 'INITIAL TIMESTEP_END'
    force_preaux = true
  []
[]

[UserObjects]
  [entropy_jumps_g]
    saturation = saturation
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
    saturation = saturation
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_w
    density = fracture_intrinsic_density_w
    porosity = eg_porosity
    wave_speed = eg_w_speed
    execute_on = 'INITIAL TIMESTEP_END'
    type = ReferenceEGFluxJumpIndicator
    force_preaux = true
  []
[]

[Executioner]
  type = Transient
  solve_type = NEWTON
  scheme = implicit-euler
  nl_rel_tol = 1e-10
  nl_abs_tol = 1e-11
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  end_time = 1.0
  dt = 0.003125
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  exodus = true
  csv = true
  sync_times = '0.5 1'
[]
