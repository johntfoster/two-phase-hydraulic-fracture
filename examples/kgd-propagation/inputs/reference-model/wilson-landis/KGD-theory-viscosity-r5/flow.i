[Problem]
  type = FractureProblem
  recover_function_domain_errors = true
[]
[Mesh]
  [disk]
    type = FileMeshGenerator
    file = /home/jfoster/projects/research/reactive_transport/four-phase-compressible-fracture/.agent-runtime/reference-model/wilson-landis/KGD-theory-viscosity-r5/disk.msh
  []
  [starter]
    type = BoundingBoxNodeSetGenerator
    input = disk
    new_boundary = starter
    bottom_left = '-1e-9 -1e-9 0'
    top_right = '5.000000001 1e-9 0'
  []
  [faces]
    type = LowerDBlockFromSidesetGenerator
    input = starter
    sidesets = 'outer'
    new_block_id = 10
    new_block_name = BOUNDARY_SIDE_LOWERD_SUBDOMAIN_NORMAL_FLOW
  []
[]
[Variables]
  [ux]
    order = SECOND
    block = domain
    scaling = 100.0
  []
  [uy]
    order = SECOND
    block = domain
    scaling = 100.0
  []
  [qx]
    order = SECOND
    block = domain
    scaling = 100.0
  []
  [qy]
    order = SECOND
    block = domain
    scaling = 100.0
  []
  [d]
    block = domain
    scaling = 10000.0
  []
  [pw]
    block = domain
    scaling = 99999999.99999999
  []
  [pressure_cell]
    family = MONOMIAL
    order = CONSTANT
    block = domain
    scaling = 99999999.99999999
  []
  [pressure_gauge]
    family = SCALAR
    order = FIRST
    scaling = 100.0
  []
  [amplitudes]
    family = SCALAR
    order = NINTH
    scaling = 100.0
  []
  [normal_reaction_w]
    family = MONOMIAL
    order = CONSTANT
    block = 10
    scaling = 99999999.99999999
  []
[]
[AuxVariables]
  [bounds_dummy]
    block = domain
  []
  [water_mass_cell]
    family = MONOMIAL
    order = CONSTANT
    block = domain
  []
  [cell_h]
    family = MONOMIAL
    order = CONSTANT
    block = domain
  []
[]
[Functions]
  [starter]
    type = ParsedFunction
    expression = 'exp(-sqrt(max(x-5,0)^2+y*y)/2)'
  []
  [source]
    type = ConstantFunction
    value = 2.5e-09
  []
[]
[ICs]
  [ux]
    type = SolutionIC
    variable = ux
    solution_uo = prepared_fields
    from_variable = ux
    block = domain
    from_subdomains = domain
  []
  [uy]
    type = SolutionIC
    variable = uy
    solution_uo = prepared_fields
    from_variable = uy
    block = domain
    from_subdomains = domain
  []
  [d]
    type = SolutionIC
    variable = d
    solution_uo = prepared_fields
    from_variable = d
    block = domain
    from_subdomains = domain
  []
  [amplitudes]
    type = ScalarComponentIC
    variable = amplitudes
    values = '3.1231784015411e-12 -5.3834708477418e-12 1.7972516360933e-12 -2.5489112126025e-15 -5.0910272495402e-16 -1.958436114759e-18 -1.0919878119998e-18 -1.1242092341793e-19 -3.6071136162098e-19'
  []
[]
[Materials]
  [active]
    type = ADReferenceDamageEnergy
    displacements = 'ux uy'
    damage = d
    pressure_w = pw
    pressure_enrichment = pressure_cell
    G = .375
    K = .625
    K_s = 0.6256295397243476
    reference_fraction = 0.999
    reference_density = '1 1 1'
    fluid_bulk = '0 0'
    toughness = 9.384384384384384e-11
    length = 2
    degradation_shape = 1.01
    block = domain
    beta_s = 0.0
    flow_drag_exponent = 8
  []
  [stretch]
    type = ADQ1ApparentViscosityStretch
    displacement_x = ux
    displacement_y = uy
    use_vertex_reconstruction = true
    block = domain
  []
  [flow]
    type = ADFractureFluidBalance
    phase = w
    velocity = 'qx qy'
    solid_velocity = 'ux uy'
    solid_velocity_from_displacement = true
    damage = d
    mass_property = fracture_water_reference_mass
    fraction_property = fracture_water_fraction
    fraction_gradient_property = fracture_water_fraction_gradient
    pressure_property = fracture_pressure_w
    viscosity = 7.745966692414835e-12
    permeability = 1e-18
    relative_volume_flux_form = true
    include_inertia = false
    block = domain
    minimum_open_stretch = 1.00002
    smooth_viscosity_scaling = true
    apparent_viscosity_stretch = fracture_apparent_viscosity_stretch
    element_mean_fraction = true
  []
  [sensitivity]
    type = ADGenericConstantMaterial
    prop_names = log_sensitivity
    prop_values = 0
    block = domain
  []
  [transport]
    type = ReferenceEGBrinkmanTransport
    prefix = eg_w
    density = fracture_intrinsic_density_w
    porosity = fracture_water_fraction
    phase_fraction = fracture_water_fraction
    relative_permeability = unit_relative_k
    log_mobility_sensitivity = log_sensitivity
    negative_volume_flux = fracture_volume_gradient_w
    viscosity = 7.745966692414835e-12
    permeability = 1e-18
    shear_viscosity = fracture_flow_viscosity_w
    block = domain
  []
  [boundary_marker]
    type = GenericConstantMaterial
    block = 10
    prop_names = unused_boundary_marker
    prop_values = 0
  []
  [eg_pressure_enrichment_w]
    type = ADParsedMaterial
    property_name = eg_pressure_enrichment_w
    coupled_variables = pressure_cell
    expression = pressure_cell
    block = domain
  []
  [unit_relative_k]
    type = ADGenericConstantMaterial
    prop_names = unit_relative_k
    prop_values = 1
    block = domain
  []
[]
[Kernels]
  [ux]
    type = ADFractureMixtureMomentum
    variable = ux
    component = 0
    fluid_phases = w
    include_inertia = false
    block = domain
  []
  [uy]
    type = ADFractureMixtureMomentum
    variable = uy
    component = 1
    fluid_phases = w
    include_inertia = false
    block = domain
  []
  [qx]
    type = ADFractureWeakBalance
    variable = qx
    local = fracture_momentum_local_w_0
    gradient = fracture_momentum_gradient_w_0
    block = domain
  []
  [qy]
    type = ADFractureWeakBalance
    variable = qy
    local = fracture_momentum_local_w_1
    gradient = fracture_momentum_gradient_w_1
    block = domain
  []
  [damage]
    type = ADFractureWeakBalance
    variable = d
    local = fracture_damage_force
    gradient = fracture_microstress
    block = domain
  []
  [pw]
    type = ADFractureWeakBalance
    variable = pw
    local = fracture_water_mass_rate
    gradient = fracture_mass_gradient_w
    block = domain
  []
  [pressure_cell]
    type = ADFractureWeakBalance
    variable = pressure_cell
    local = fracture_water_mass_rate
    block = domain
  []
  [pressure_gauge]
    type = ScalarLagrangeMultiplier
    variable = pressure_cell
    lambda = pressure_gauge
    block = domain
  []
[]
[DGKernels]
  [mass]
    type = ADEGPhaseMassFlux
    variable = pressure_cell
    negative_mass_flux = fracture_mass_gradient_w
    pressure = eg_pressure_enrichment_w
    mobility = eg_w_mobility
    block = domain
  []
[]
[UserObjects]
  [injection]
    type = ReferenceEGPointMassSource
    point = '0 0 0'
    function = source
  []
  [exterior]
    type = QuarterCircleExteriorData
    G = 0.375
    K = 0.625
    radius = 160.0
    modes = 4
  []
  [prepared_fields]
    type = SolutionUserObject
    mesh = /home/jfoster/projects/research/reactive_transport/four-phase-compressible-fracture/build/reference-model/wilson-landis/KGD-theory-viscosity-r5-prepare.e
    system_variables = 'ux uy d'
    timestep = LATEST
    nodal_variable_order = SECOND
  []
[]
[DiracKernels]
  [pw]
    type = ReferenceEGPointMassInjection
    variable = pw
    source = injection
  []
  [pressure_cell]
    type = ReferenceEGPointMassInjection
    variable = pressure_cell
    source = injection
  []
[]
[ScalarKernels]
  [gauge]
    type = AverageValueConstraint
    variable = pressure_gauge
    pp_name = integral_pressure_cell
    value = 0
  []
  [exterior]
    type = ADQuarterCircleExteriorModes
    variable = amplitudes
    exterior = exterior
  []
[]
[BCs]
  [symmetry_x]
    type = DirichletBC
    variable = ux
    boundary = symmetry_x
    value = 0
  []
  [symmetry_y]
    type = DirichletBC
    variable = uy
    boundary = symmetry_y
    value = 0
  []
  [starter]
    type = DirichletBC
    variable = d
    boundary = starter
    value = 1
  []
  [qx_symmetry]
    type = DirichletBC
    variable = qx
    boundary = symmetry_x
    value = 0
  []
  [qy_symmetry]
    type = DirichletBC
    variable = qy
    boundary = symmetry_y
    value = 0
  []
  [exterior_ux]
    type = ADQuarterCircleExterior
    variable = ux
    component = 0
    boundary = outer
    amplitudes = amplitudes
    exterior = exterior
  []
  [normal_qx]
    type = ADPhaseNoNormalFlow
    variable = qx
    component = 0
    boundary = outer
    multiplier = normal_reaction_w
    pressure = fracture_pressure_w
    relative_volume_flux_form = true
    negative_volume_flux = fracture_volume_gradient_w
  []
  [exterior_uy]
    type = ADQuarterCircleExterior
    variable = uy
    component = 1
    boundary = outer
    amplitudes = amplitudes
    exterior = exterior
  []
  [normal_qy]
    type = ADPhaseNoNormalFlow
    variable = qy
    component = 1
    boundary = outer
    multiplier = normal_reaction_w
    pressure = fracture_pressure_w
    relative_volume_flux_form = true
    negative_volume_flux = fracture_volume_gradient_w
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
[AuxKernels]
  [mass]
    type = ADMaterialRealAux
    variable = water_mass_cell
    property = fracture_water_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
    block = domain
  []
  [cell_h]
    type = ElementLengthAux
    variable = cell_h
    block = domain
    method = min
    execute_on = INITIAL
  []
[]
[Postprocessors]
  [water_mass]
    type = ADElementIntegralMaterialProperty
    mat_prop = fracture_water_reference_mass
    execute_on = 'INITIAL TIMESTEP_END'
    block = domain
  []
  [pressure_continuous]
    type = PointValue
    variable = pw
    point = '0 0 0'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [pressure_enrichment]
    type = PointValue
    variable = pressure_cell
    point = '0 0 0'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tip_damage]
    type = PointValue
    variable = d
    point = '5.5 0 0'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [integral_pressure_cell]
    type = ElementIntegralVariablePostprocessor
    variable = pressure_cell
    execute_on = 'INITIAL LINEAR TIMESTEP_END'
    block = domain
  []
  [upper_displacement_probe]
    type = PointValue
    variable = uy
    point = '0 2 0'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_0]
    type = ScalarVariable
    variable = amplitudes
    component = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_1]
    type = ScalarVariable
    variable = amplitudes
    component = 1
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_2]
    type = ScalarVariable
    variable = amplitudes
    component = 2
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_3]
    type = ScalarVariable
    variable = amplitudes
    component = 3
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_4]
    type = ScalarVariable
    variable = amplitudes
    component = 4
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_5]
    type = ScalarVariable
    variable = amplitudes
    component = 5
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_6]
    type = ScalarVariable
    variable = amplitudes
    component = 6
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_7]
    type = ScalarVariable
    variable = amplitudes
    component = 7
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [modal_8]
    type = ScalarVariable
    variable = amplitudes
    component = 8
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[Dampers]
  [ux]
    type = MaxIncrement
    variable = ux
    max_increment = 2e-05
  []
  [uy]
    type = MaxIncrement
    variable = uy
    max_increment = 2e-05
  []
  [d]
    type = MaxIncrement
    variable = d
    max_increment = 0.1
  []
[]
[Executioner]
  dtmax = 50000.0
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dtmin = 0.078125
  end_time = 2510019.9999999995
  nl_abs_tol = 1e-09
  nl_rel_tol = 1e-06
  nl_max_its = 40
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_24 -mat_mumps_icntl_25 -mat_mumps_cntl_3 -mat_mumps_icntl_14 -snes_linesearch_type'
  petsc_options_value = 'vinewtonrsls preonly lu mumps 1 0 1e-14 400 bt'
  [TimeStepper]
    type = IterationAdaptiveDT
    dt = 10.0
    optimal_iterations = 8
    iteration_window = 2
    growth_factor = 1.2
    cutback_factor = 0.5
  []
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  exodus = true
  checkpoint = true
[]
