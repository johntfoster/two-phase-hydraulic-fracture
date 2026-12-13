[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 8
  xmax = 1.0
  elem_type = EDGE3
[]
[Variables]
  [qg]
    order = SECOND
  []
  [qw]
    order = SECOND
  []
[]
[AuxVariables]
  [disp]
    order = SECOND
    initial_condition = 0
  []
  [zero]
    initial_condition = 0
  []
  [damage]
    initial_condition = 1
  []
  [pw]
    initial_condition = 0
  []
  [sg]
  []
  [vs]
  []
  [tau_g]
    family = MONOMIAL
    order = CONSTANT
  []
  [tau_w]
    family = MONOMIAL
    order = CONSTANT
  []
[]
[Functions]
  [sg]
    type = ParsedFunction
    expression = '.7-.3*x/1.0'
  []
  [vs]
    type = ParsedFunction
    expression = '.2*x/1.0'
  []
  [body_g]
    type = ParsedFunction
    expression = '-0.00480398011775221/(0.560464347071091+-0.24019900588761045*x)'
  []
  [body_w]
    type = ParsedFunction
    expression = '-0.07205970176628314/(0.24019900588761045+0.24019900588761045*x)'
  []
[]
[ICs]
  [sg]
    type = FunctionIC
    variable = sg
    function = sg
  []
  [vs]
    type = FunctionIC
    variable = vs
    function = vs
  []
[]
[Materials]
  [active_energy]
    type = ADReferenceDamageEnergy
    displacements = disp
    damage = damage
    pressure_w = pw
    gas_saturation = sg
    G = 0.1
    K = 0.2
    K_s = 10
    reference_fraction = 0.2
    reference_density = '2 .8 1.2'
    fluid_bulk = '0 0'
    toughness = .04
    length = .6
    degradation_shape = 1.01
    beta_s = 0.1
  []
  [flow_g]
    type = ADFractureFluidBalance
    phase = g
    velocity = 'zero qg'
    solid_velocity = 'zero vs'
    damage = damage
    mass_property = fracture_gas_reference_mass
    fraction_property = fracture_gas_fraction
    fraction_gradient_property = fracture_gas_fraction_gradient
    pressure_property = fracture_pressure_g
    viscosity = 0.2
    permeability = 1.0
    include_inertia = false
    relative_volume_flux_form = true
    mean_pressure_gradient = '0 0 0'
  []
  [bodypower_g]
    type = ADParsedMaterial
    property_name = bodypower_g
    coupled_variables = qg
    material_property_names = fracture_gas_fraction
    expression = '-(0.00480398011775221)*qg/fracture_gas_fraction'
  []
  [dragpower_g]
    type = ADParsedMaterial
    property_name = dragpower_g
    coupled_variables = qg
    material_property_names = fracture_drag_weight
    expression = '0.2*fracture_drag_weight*qg^2'
  []
  [flow_w]
    type = ADFractureFluidBalance
    phase = w
    velocity = 'zero qw'
    solid_velocity = 'zero vs'
    damage = damage
    mass_property = fracture_water_reference_mass
    fraction_property = fracture_water_fraction
    fraction_gradient_property = fracture_water_fraction_gradient
    pressure_property = fracture_pressure_w
    viscosity = 1.0
    permeability = 1.0
    include_inertia = false
    relative_volume_flux_form = true
    mean_pressure_gradient = '0 0 0'
  []
  [bodypower_w]
    type = ADParsedMaterial
    property_name = bodypower_w
    coupled_variables = qw
    material_property_names = fracture_water_fraction
    expression = '-(0.07205970176628314)*qw/fracture_water_fraction'
  []
  [dragpower_w]
    type = ADParsedMaterial
    property_name = dragpower_w
    coupled_variables = qw
    material_property_names = fracture_drag_weight
    expression = '1.0*fracture_drag_weight*qw^2'
  []
[]
[AuxKernels]
  [tau_g]
    type = ADMaterialRankTwoTensorAux
    variable = tau_g
    property = fracture_viscous_piola_g
    i = 1
    j = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tau_w]
    type = ADMaterialRankTwoTensorAux
    variable = tau_w
    property = fracture_viscous_piola_w
    i = 1
    j = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[Kernels]
  [momentum_g]
    type = ADFractureWeakBalance
    variable = qg
    local = fracture_momentum_local_g_1
    gradient = fracture_momentum_gradient_g_1
  []
  [body_g]
    type = ADBodyForce
    variable = qg
    function = body_g
  []
  [momentum_w]
    type = ADFractureWeakBalance
    variable = qw
    local = fracture_momentum_local_w_1
    gradient = fracture_momentum_gradient_w_1
  []
  [body_w]
    type = ADBodyForce
    variable = qw
    function = body_w
  []
[]
[BCs]
  [g_left]
    type = DirichletBC
    variable = qg
    boundary = left
    value = 0.3923250429497637
  []
  [g_right]
    type = DirichletBC
    variable = qg
    boundary = right
    value = 0.12810613647339222
  []
  [w_left]
    type = DirichletBC
    variable = qw
    boundary = left
    value = 0.24019900588761045
  []
  [w_right]
    type = DirichletBC
    variable = qw
    boundary = right
    value = 0.5284378129527431
  []
[]
[Postprocessors]
  [tau_g_left]
    type = ADSideAverageMaterialProperty
    property = fracture_viscous_piola_g
    component = '1 0'
    boundary = left
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tau_g_right]
    type = ADSideAverageMaterialProperty
    property = fracture_viscous_piola_g
    component = '1 0'
    boundary = right
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tau_integral_g]
    type = ElementIntegralVariablePostprocessor
    variable = tau_g
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [flux_g]
    type = ElementIntegralVariablePostprocessor
    variable = qg
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [fraction_integral_g]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_gas_fraction
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [heating_g]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_viscous_dissipation_g
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [bodypower_g]
    type = ADElementIntegralMaterialProperty
    mat_prop = bodypower_g
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [dragpower_g]
    type = ADElementIntegralMaterialProperty
    mat_prop = dragpower_g
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tau_w_left]
    type = ADSideAverageMaterialProperty
    property = fracture_viscous_piola_w
    component = '1 0'
    boundary = left
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tau_w_right]
    type = ADSideAverageMaterialProperty
    property = fracture_viscous_piola_w
    component = '1 0'
    boundary = right
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tau_integral_w]
    type = ElementIntegralVariablePostprocessor
    variable = tau_w
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [flux_w]
    type = ElementIntegralVariablePostprocessor
    variable = qw
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [fraction_integral_w]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_water_fraction
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [heating_w]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_viscous_dissipation_w
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [bodypower_w]
    type = ADElementIntegralMaterialProperty
    mat_prop = bodypower_w
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [dragpower_w]
    type = ADElementIntegralMaterialProperty
    mat_prop = dragpower_w
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
