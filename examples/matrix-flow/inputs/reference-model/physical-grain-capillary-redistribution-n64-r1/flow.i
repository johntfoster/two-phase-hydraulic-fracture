[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 64
  elem_type = EDGE3
[]

[Variables]
  [pressure]
  []
  [pressure_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [saturation]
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
  [entropy_viscosity]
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
  [entropy_viscosity]
    type = ReferenceEGEntropyViscosityAux
    saturation = saturation
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    reference_mass = fracture_gas_reference_mass
    wave_speed = eg_g_speed
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps
    execute_on = 'INITIAL TIMESTEP_END'
    variable = entropy_viscosity
    quantity = viscosity
  []
  [entropy_residual]
    type = ReferenceEGEntropyViscosityAux
    saturation = saturation
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    reference_mass = fracture_gas_reference_mass
    wave_speed = eg_g_speed
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps
    execute_on = 'INITIAL TIMESTEP_END'
    variable = entropy_residual
    quantity = residual
  []
  [linear_viscosity]
    type = ReferenceEGEntropyViscosityAux
    saturation = saturation
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    reference_mass = fracture_gas_reference_mass
    wave_speed = eg_g_speed
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps
    execute_on = 'INITIAL TIMESTEP_END'
    variable = linear_viscosity
    quantity = linear_viscosity
  []
  [transport_speed]
    type = ReferenceEGEntropyViscosityAux
    saturation = saturation
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    reference_mass = fracture_gas_reference_mass
    wave_speed = eg_g_speed
    entropy_spread = entropy_spread
    flux_jump_indicator = entropy_jumps
    execute_on = 'INITIAL TIMESTEP_END'
    variable = transport_speed
    quantity = wave_speed
  []
[]

[Functions]
  [initial_saturation]
    type = ParsedFunction
    expression = '.5+.1*cos(pi*x)'
  []  [initial_pressure]
    type = ParsedFunction
    expression = '-.01*cos(pi*x)'
  []  [initial_gas_flux]
    type = ParsedFunction
    expression = '.01*pi*sin(pi*x)'
  []  [initial_water_flux]
    type = ParsedFunction
    expression = '-.01*pi*sin(pi*x)'
  [][]

[Materials]
  [active_energy]
    type = ADReferenceDamageEnergy
    beta_s = 1e-14
    capillary_offset = 0
    capillary_curvature = 0.2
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
    expression = '1'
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
    expression = '1'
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
    expression = '0'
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
    expression = '0'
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
  [eg_pressure_enrichment]
    type = ADParsedMaterial
    property_name = eg_pressure_enrichment
    coupled_variables = pressure_cell
    expression = pressure_cell
  []
  [gas_pressure_enrichment]
    type = ADParsedMaterial
    property_name = eg_gas_pressure_enrichment
    coupled_variables = 'pressure_cell saturation_cell'
    expression = 'pressure_cell+0.2*saturation_cell'
  [][]

[Kernels]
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
    type = ADEGEntropyDiffusion
    variable = pressure
    saturation = saturation
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
  []
  [saturation_entropy]
    type = ADEGEntropyDiffusion
    variable = saturation
    saturation = saturation
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
  []
[]

[DGKernels]
  [pressure_g]
    type = ADEGPhaseMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_g
    pressure = eg_gas_pressure_enrichment
    mobility = eg_g_mobility
    penalty = 4
  []
  [saturation_g]
    type = ADEGPhaseMassFlux
    variable = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    pressure = eg_gas_pressure_enrichment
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
    type = ADEGEntropyDiffusionFace
    variable = pressure
    saturation = saturation
    saturation_enrichment = saturation_cell
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    penalty = 4
  []
  [pressure_cell_entropy]
    type = ADEGEntropyDiffusionFace
    variable = pressure_cell
    saturation = saturation
    saturation_enrichment = saturation_cell
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    penalty = 4
  []
  [saturation_entropy]
    type = ADEGEntropyDiffusionFace
    variable = saturation
    saturation = saturation
    saturation_enrichment = saturation_cell
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
    penalty = 4
  []
  [saturation_cell_entropy]
    type = ADEGEntropyDiffusionFace
    variable = saturation_cell
    saturation = saturation
    saturation_enrichment = saturation_cell
    viscosity = entropy_viscosity
    density = fracture_intrinsic_density_g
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
  [gas_closed]
    type = DirichletBC
    variable = qg
    boundary = 'left right'
    value = 0
  []  [water_closed]
    type = DirichletBC
    variable = qw
    boundary = 'left right'
    value = 0
  [][]

[Dampers]
  [saturation]
    type = FracturePositivityDamper
    positive_variables = ''
    saturation = saturation
    saturation_enrichment = saturation_cell
  []
[]

[Postprocessors]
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
    type = ReferenceEGEntropySpread
    saturation = saturation
    saturation_enrichment = saturation_cell
    execute_on = 'INITIAL TIMESTEP_END'
    force_preaux = true
  []
  [stored_energy]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_reference_energy
    execute_on = 'INITIAL TIMESTEP_END'
  [][]

[UserObjects]
  [entropy_jumps]
    type = ReferenceEGFluxJumpIndicator
    saturation = saturation
    saturation_enrichment = saturation_cell
    negative_mass_flux = fracture_mass_gradient_g
    density = fracture_intrinsic_density_g
    porosity = eg_porosity
    wave_speed = eg_g_speed
    execute_on = 'INITIAL TIMESTEP_END'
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
  end_time = 0.20000000000000001
  dt = 0.0031250000000000002
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
[ICs]
  [saturation]
    type = FunctionIC
    variable = saturation
    function = initial_saturation
  []
  [pressure]
    type = FunctionIC
    variable = pressure
    function = initial_pressure
  []
  [gas_flux]
    type = FunctionIC
    variable = qg
    function = initial_gas_flux
  []
  [water_flux]
    type = FunctionIC
    variable = qw
    function = initial_water_flux
  []
[]
