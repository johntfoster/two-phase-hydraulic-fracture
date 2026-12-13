[Mesh]
  [domain]
    type = CartesianMeshGenerator
    dim = 1
    dx = '91.875 8.0 0.25 8.0 91.875'
    ix = '20 32 1 32 20'
  []
  [quadratic]
    type = ElementOrderConversionGenerator
    input = domain
    conversion_type = SECOND_ORDER
  []
[]
[Variables]
  [qg]
    order = SECOND
    initial_condition = 1e-14
  []
  [q]
    order = SECOND
    initial_condition = 1e-14
  []
[]
[AuxVariables]
  [sg]
    initial_condition = 0.3
  []
  [volume_flux_g]
    family = MONOMIAL
    order = CONSTANT
  []
  [disp]
    order = SECOND
  []
  [damage]
  []
  [pw]
  []
  [zero]
  []
  [volume_flux]
    family = MONOMIAL
    order = CONSTANT
  []
[]
[Functions]
  [opening]
    type = ParsedFunction
    expression = '0.01*min(1,max(0,(x-99.875)/0.25))'
  []
  [damage]
    type = ParsedFunction
    expression = 'exp(-max(0,abs(x-100.0)-0.125)/2)'
  []
[]
[ICs]
  [opening]
    type = FunctionIC
    variable = disp
    function = opening
  []
  [damage]
    type = FunctionIC
    variable = damage
    function = damage
  []
[]
[Materials]
  [active]
    type = ADReferenceDamageEnergy
    gas_saturation = sg
    beta_s = 0
    flow_drag_exponent = 8
    displacements = disp
    damage = damage
    pressure_w = pw
    G = .375
    K = .625
    K_s = 0.6256295397243476
    reference_fraction = 0.999
    reference_density = '1 1 1'
    fluid_bulk = '0 0'
    toughness = 0
    length = 2
    degradation_shape = 1.01
  []
  [flow]
    type = ADFractureFluidBalance
    phase = w
    velocity = 'zero q'
    solid_velocity = 'zero zero'
    damage = damage
    mass_property = fracture_water_reference_mass
    fraction_property = fracture_water_fraction
    fraction_gradient_property = fracture_water_fraction_gradient
    pressure_property = fracture_pressure_w
    viscosity = 1
    permeability = 1e-14
    include_inertia = false
    relative_volume_flux_form = true
    mean_pressure_gradient = '0 -1 0'
    minimum_open_stretch = 1.0001
    smooth_viscosity_scaling = true
    slit_layer = wall
    other_fraction = fracture_gas_fraction
    other_viscosity = 0.02
  []
  [flow_g]
    type = ADFractureFluidBalance
    phase = g
    velocity = 'zero qg'
    solid_velocity = 'zero zero'
    damage = damage
    mass_property = fracture_gas_reference_mass
    fraction_property = fracture_gas_fraction
    fraction_gradient_property = fracture_gas_fraction_gradient
    pressure_property = fracture_pressure_g
    viscosity = 0.02
    permeability = 1e-14
    include_inertia = false
    relative_volume_flux_form = true
    mean_pressure_gradient = '0 -1 0'
    minimum_open_stretch = 1.0001
    smooth_viscosity_scaling = true
    slit_layer = core
    other_fraction = fracture_water_fraction
    other_viscosity = 1
  []
[]
[Kernels]
  [momentum_g]
    type = ADFractureWeakBalance
    variable = qg
    local = fracture_momentum_local_g_1
    gradient = fracture_momentum_gradient_g_1
  []
  [momentum]
    type = ADFractureWeakBalance
    variable = q
    local = fracture_momentum_local_w_1
    gradient = fracture_momentum_gradient_w_1
  []
[]
[BCs]
  [farfield_g]
    type = DirichletBC
    variable = qg
    boundary = '0 1'
    value = 1e-14
  []
  [farfield]
    type = DirichletBC
    variable = q
    boundary = '0 1'
    value = 1e-14
  []
[]
[AuxKernels]
  [volume_flux_g]
    type = ADMaterialRealVectorValueAux
    variable = volume_flux_g
    property = fracture_volume_gradient_g
    factor = -1
    component = 1
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [volume_flux]
    type = ADMaterialRealVectorValueAux
    variable = volume_flux
    property = fracture_volume_gradient_w
    factor = -1
    component = 1
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[Postprocessors]
  [flow_g]
    type = ElementIntegralVariablePostprocessor
    variable = volume_flux_g
  []
  [flow]
    type = ElementIntegralVariablePostprocessor
    variable = volume_flux
  []
[]
[VectorPostprocessors]
  [profile]
    type = LineValueSampler
    variable = 'q damage disp'
    start_point = '96 0 0'
    end_point = '104 0 0'
    sort_by = x
    num_points = 801
    execute_on = TIMESTEP_END
  []
[]
[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-10
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
[]
