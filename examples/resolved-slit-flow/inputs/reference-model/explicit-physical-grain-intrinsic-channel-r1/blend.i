[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 48
  xmax = 1.0
  elem_type = EDGE3
[]
[Variables]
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
    initial_condition = 0.4
  []
  [pw]
    initial_condition = 0
  []
  [sg]
    initial_condition = 0
  []
  [vs]
    initial_condition = 0
  []
  [tau_w]
    family = MONOMIAL
    order = CONSTANT
  []
[]
[Materials]
  [active_energy]
    type = ADReferenceDamageEnergy
    displacements = disp
    damage = damage
    pressure_w = pw
    gas_saturation = sg
    G = 1.2
    K = 3.0
    K_s = 40.0
    reference_fraction = 0.6
    reference_density = '2 .8 1.2'
    fluid_bulk = '0 0'
    toughness = .04
    length = .6
    degradation_shape = 1.01
    beta_s = 0.025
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
    permeability = 0.3
    include_inertia = false
    relative_volume_flux_form = true
    mean_pressure_gradient = '0 -1 0'
  []
  [bodypower_w]
    type = ADParsedMaterial
    property_name = bodypower_w
    coupled_variables = qw
    expression = 'qw'
  []
  [dragpower_w]
    type = ADParsedMaterial
    property_name = dragpower_w
    coupled_variables = qw
    material_property_names = fracture_drag_weight
    expression = '3.3333333333333335*fracture_drag_weight*qw^2'
  []
[]
[AuxKernels]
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
  [momentum_w]
    type = ADFractureWeakBalance
    variable = qw
    local = fracture_momentum_local_w_1
    gradient = fracture_momentum_gradient_w_1
  []
[]
[BCs]
  [w_left]
    type = DirichletBC
    variable = qw
    boundary = left
    value = 0.0
  []
  [w_right]
    type = DirichletBC
    variable = qw
    boundary = right
    value = 0.0
  []
[]
[Postprocessors]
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
