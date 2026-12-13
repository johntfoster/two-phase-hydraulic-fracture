[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 200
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
    time_sequence = '0 1.2049476923076916 1.3939889575042548 1.6126884395472862 1.8656991427721037 2.158404069863423 2.497030749492102 2.8887837319096743 3.341997871449265 3.86631565713922 4.472892364278338 5.174633391734733 5.986468834506901 6.925671133295149 8.012222559329242 9.269240352982372 10.723468561331305 12.405847038895946 14.352169717498196 16.60384615045228 19.208782533540575 22.222400947192728 25.708818505051198 29.742211496240607 34.4083935445459 39.80664136108362 46.051806934796716 53.27676109929559 61.63522046486119 71.30501786082239 82.49188586955516 95.4338339497786 110.40621227590584 127.72757003063549 147.76643279058672 170.94914319921588 197.76893174352722 228.7964106225207 264.69171397272515 306.21854274370656 354.26041303938047 409.8394536214341 474.1381525065964 548.5245153338047 634.5811707654125 734.1390421628506 849.3163019282631 982.5634372965144 1136.7153863879148 1315.0518537574023 1521.367088701146 1760.0506109092066 2036.1806009663167 2355.6319426574837 2725.2012157638983 3152.751298669626 3647.3786573138523 4219.606879693382 4881.610573514857 5647.4743905962305 6533.492688966382 7558.516208210816 8744.353133855568 10116.233083750914 11703.343888131994 13539.452583776489 15663.623834400698 18121.05106225581 20964.017973906284 24253.010937410527 28058.005877608648 32459.957069230415 37552.51950307457 43444.041469960954 50259.86975625325 58145.016495810014 67267.24441774716 77820.63613109483 90029.72338570295 104154.26416268457 120494.76923076915'
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
