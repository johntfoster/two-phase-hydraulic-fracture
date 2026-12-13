[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 400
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
    time_sequence = '0 1.2049476923076916 1.2954323408654353 1.3927118666422402 1.4972965258766786 1.6097348921191243 1.7306167336417042 1.8605761069252191 2.000294682449138 2.1505053202293505 2.3119959138582247 2.4856135232100063 2.6722688174886238 2.872940851922904 3.088682203164106 3.3206244903223303 3.5699843106010083 3.8380696206635 4.126286597203597 4.436147012705489 4.769276165080878 5.127421402776365 5.51246129006734 5.926415460612824 6.3714552109556095 6.849914889533513 7.364304140939824 7.917321069657357 8.51186639231343 9.15105865268773 9.838250579279933 10.577046671236651 11.371322104880383 12.225243060010326 13.143288572591443 14.13027402845493 15.191376421240683 16.332161507066093 17.55861299835443 18.87716394995196 20.294730502162217 21.81874815768825 23.457210782764786 25.218712537051246 27.112492952218968 29.148485395681305 31.33736917367131 33.69062554696115 36.2205979530404 38.94055675063386 41.86476882616044 45.008572427237425 48.388457615750966 52.02215276248977 55.92871753702871 60.12864288061871 64.64395848646623 69.49834835116395 74.71727500337005 80.32811306134761 86.36029281990821 92.84545461990933 99.81761481001433 107.31334417122716 115.37195974008468 124.03573103666817 133.35010177915345 143.3639282478504 154.12973554901248 165.70399312258448 178.14741093900147 191.525257938663 205.90770438438477 221.3701899225497 237.99381928353964 255.86578769699275 275.0798382533061 295.73675361035504 317.94488462456684 341.82071867914584 367.48949069048757 395.08583999765887 424.75451658050997 456.6511403107022 490.9430172181324 527.8100170542692 567.4455167554609 610.0574147549086 655.8692214636504 705.1212316403918 758.0717847995849 814.9986202689008 876.2003340037469 941.9979448001677 1012.7365781213524 1088.7872763698226 1170.5489451006763 1258.450445384248 1352.952843293196 1454.5518283131416 1563.7803133620425 1681.211230056103 1807.460533884068 1943.190435052866 2089.1128719511717 2245.9932454501504 2414.654433628706 2595.981107981556 2790.9243737497027 3000.5067587130993 3225.827576612936 3468.068693336175 3728.5007261073574 4008.48970820416 4309.50425415473 4633.12326300024 4981.044200028128 5355.092000416004 5757.228641487967 6189.563433792459 6654.364084980859 7154.068594519867 7691.298041628366 8268.87033351496 8889.81498602905 9557.389014254011 10275.094016392464 11046.694540553348 11876.237830778991 12768.075055885543 13726.88413246717 14757.69426177694 15865.912309186197 17057.351164590138 18338.26023251658 19715.358211866907 21195.86833722699 22787.55626659849 24498.77081428066 26338.487742557823 28316.356841890654 30442.752546559856 32728.828351253316 35186.575314026646 37828.884952499546 40669.61686319578 43723.67141870644 47007.06792399288 50537.02864177842 54332.06912776514 58412.09534950547 62798.50809834363 67514.31524209327 72584.25240724746 78034.91272372802 83894.88631272086 90194.91024924537 96968.02978605278 104249.7716845113 112078.33056164597 120494.76923076915'
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
