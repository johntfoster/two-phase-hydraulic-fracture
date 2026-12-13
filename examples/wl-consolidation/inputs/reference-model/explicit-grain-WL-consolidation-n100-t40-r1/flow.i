[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 100
  xmax = 200.0
  elem_type = EDGE3
[]
[Variables]
  [u]
    order = SECOND
  []
  [vs]
    order = SECOND
  []
  [q]
    order = SECOND
  []
  [pw]
    initial_condition = 2.1451054541057517e-05
  []
  [pressure_cell]
    family = MONOMIAL
    order = CONSTANT
  []
  [pressure_gauge]
    family = SCALAR
    order = FIRST
  []
[]
[AuxVariables]
  [damage]
  []
[]
[Functions]
  [initial_u]
    type = ParsedFunction
    expression = '-3.2430895235857626e-05*(x-200.0)'
  []
  [load]
    type = ConstantFunction
    value = 0.0001
  []
[]
[ICs]
  [initial]
    type = FunctionIC
    variable = u
    function = initial_u
  []
[]
[Materials]
  [active]
    type = ADReferenceDamageEnergy
    beta_s = 0
    displacements = u
    damage = damage
    pressure_w = pw
    pressure_enrichment = pressure_cell
    G = 1
    K = 1.452380952380952
    K_s = 2.64069264069264
    reference_fraction = .9
    reference_density = '1 1 1'
    fluid_bulk = '0 0.18252871086853764'
    toughness = 0
    length = 2
    degradation_shape = 1.01
  []
  [flow]
    type = ADFractureFluidBalance
    phase = w
    velocity = q
    solid_velocity = vs
    damage = damage
    mass_property = fracture_water_reference_mass
    fraction_property = fracture_water_fraction
    fraction_gradient_property = fracture_water_fraction_gradient
    pressure_property = fracture_pressure_w
    viscosity = 1
    permeability = 1
    relative_volume_flux_form = true
    include_inertia = false
  []
  [transport_constants]
    type = ADGenericConstantMaterial
    prop_names = 'kr log_sensitivity'
    prop_values = '1 0'
  []
  [transport]
    type = ReferenceEGBrinkmanTransport
    prefix = eg_w
    density = fracture_intrinsic_density_w
    porosity = fracture_water_fraction
    phase_fraction = fracture_water_fraction
    relative_permeability = kr
    log_mobility_sensitivity = log_sensitivity
    negative_volume_flux = fracture_volume_gradient_w
    viscosity = 1
    permeability = 1
  []
[]
[Kernels]
  [kinematics]
    type = ADFractureSolidKinematics
    variable = u
    solid_velocity = vs
  []
  [aggregate]
    type = ADFractureMixtureMomentum
    variable = vs
    component = 0
    fluid_phases = w
    include_inertia = false
  []
  [flow]
    type = ADFractureWeakBalance
    variable = q
    local = fracture_momentum_local_w_0
    gradient = fracture_momentum_gradient_w_0
  []
  [pressure_mass]
    type = ADFractureWeakBalance
    variable = pw
    local = fracture_water_mass_rate
    gradient = fracture_mass_gradient_w
  []
  [pressure_cell_mass]
    type = ADFractureWeakBalance
    variable = pressure_cell
    local = fracture_water_mass_rate
  []
  [pressure_gauge]
    type = ScalarLagrangeMultiplier
    variable = pressure_cell
    lambda = pressure_gauge
  []
[]
[DGKernels]
  [mass]
    type = ADEGPhaseMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_w
    pressure = fracture_pressure_w
    mobility = eg_w_mobility
  []
[]
[ScalarKernels]
  [gauge]
    type = AverageValueConstraint
    variable = pressure_gauge
    pp_name = integral_pressure_cell
    value = 0
  []
[]
[BCs]
  [u]
    type = DirichletBC
    variable = u
    boundary = right
    value = 0
  []
  [vs]
    type = DirichletBC
    variable = vs
    boundary = right
    value = 0
  []
  [q]
    type = DirichletBC
    variable = q
    boundary = right
    value = 0
  []
  [traction_vs]
    type = ADFractureReservoirTraction
    variable = vs
    component = 0
    boundary = left
    pressure = load
  []
  [traction_q]
    type = ADFractureReservoirTraction
    variable = q
    component = 0
    boundary = left
    pressure = load
  []
  [open_pw]
    type = ADEGPhaseReservoirMassFlux
    variable = pw
    negative_mass_flux = fracture_mass_gradient_w
    pressure = fracture_pressure_w
    mobility = eg_w_mobility
    reservoir_pressure = load
    boundary = left
  []
  [open_pressure_cell]
    type = ADEGPhaseReservoirMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_w
    pressure = fracture_pressure_w
    mobility = eg_w_mobility
    reservoir_pressure = load
    boundary = left
  []
[]
[Postprocessors]
  [pressure_right]
    type = ADSideAverageMaterialProperty
    property = fracture_pressure_w
    boundary = right
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [surface_displacement]
    type = PointValue
    variable = u
    point = '0 0 0'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [water_mass]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_water_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [integral_pressure_cell]
    type = ElementIntegralVariablePostprocessor
    variable = pressure_cell
    execute_on = 'INITIAL LINEAR TIMESTEP_END'
  []
  [water_outflow]
    type = ReferenceEGReservoirOutflow
    boundary = left
    negative_mass_flux = fracture_mass_gradient_w
    pressure = fracture_pressure_w
    mobility = eg_w_mobility
    reservoir_pressure = load
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = 1.2049476923076916
  end_time = 120494.76923076915
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-9
  nl_max_its = 15
  [Quadrature]
    order = FIFTH
  []
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [TimeStepper]
    type = FractureTimeSequenceStepper
    time_sequence = '0 1.2049476923076916 1.618725925662736 2.174595328195858 2.9213499125710056 3.92453952283574 5.272223775735533 7.0827019016351755 9.514897007653666 12.782306289829194 17.17174173883126 23.06850639150659 30.990216090403415 41.632235612943646 55.92871753702865 75.13460181235669 100.93577392980409 135.59705133265228 182.16098826266386 244.71495005761872 328.7499005843781 441.6423970370084 593.3021014268954 797.0416470864163 1070.7452167494198 1438.4384095646353 1932.3971993937544 2595.981107981553 3487.439287901772 4685.023611846424 6293.857593364573 8455.164090398488 11358.661796055516 15259.218676037603 20499.224185369567 27538.644089420737 36995.396090406495 49699.590417084 66766.39659674927 89693.93262810653 120494.76923076915'
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
