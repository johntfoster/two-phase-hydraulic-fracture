[Problem]
  type = FractureProblem
  recover_function_domain_errors = true
[]
[Mesh]
  [disk]
    type = FileMeshGenerator
    file = /home/jfoster/projects/research/reactive_transport/four-phase-compressible-fracture/.agent-runtime/reference-model/wilson-landis/KGD-theory-toughness-r4/disk.msh
  []
  [starter]
    type = BoundingBoxNodeSetGenerator
    input = disk
    new_boundary = starter
    bottom_left = '-1e-9 -1e-9 0'
    top_right = '5.000000001 1e-9 0'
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
  [d]
    block = domain
    scaling = 10000.0
  []
  [amplitudes]
    family = SCALAR
    order = NINTH
    scaling = 100.0
  []
[]
[AuxVariables]
  [pw]
    block = domain
  []
  [bounds_dummy]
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
  [damage]
    type = FunctionIC
    variable = d
    function = starter
  []
[]
[Materials]
  [active]
    type = ADReferenceDamageEnergy
    displacements = 'ux uy'
    damage = d
    pressure_w = pw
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
[]
[Kernels]
  [ux]
    type = ADFractureMixtureMomentum
    variable = ux
    component = 0
    fluid_phases = ''
    include_inertia = false
    block = domain
  []
  [uy]
    type = ADFractureMixtureMomentum
    variable = uy
    component = 1
    fluid_phases = ''
    include_inertia = false
    block = domain
  []
  [damage]
    type = ADFractureWeakBalance
    variable = d
    local = fracture_damage_force
    gradient = fracture_microstress
    block = domain
  []
[]
[UserObjects]
  [exterior]
    type = QuarterCircleExteriorData
    G = 0.375
    K = 0.625
    radius = 160.0
    modes = 4
  []
[]
[ScalarKernels]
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
  [exterior_ux]
    type = ADQuarterCircleExterior
    variable = ux
    component = 0
    boundary = outer
    amplitudes = amplitudes
    exterior = exterior
  []
  [exterior_uy]
    type = ADQuarterCircleExterior
    variable = uy
    component = 1
    boundary = outer
    amplitudes = amplitudes
    exterior = exterior
  []
[]
[Bounds]
  [lower]
    type = ConstantBounds
    variable = bounds_dummy
    bounded_variable = d
    bound_type = lower
    bound_value = 0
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
  [energy]
    type = ADElementIntegralMaterialProperty
    block = domain
    mat_prop = fracture_reference_energy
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
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-10
  nl_max_its = 60
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14 -snes_linesearch_type'
  petsc_options_value = 'vinewtonrsls preonly lu mumps 400 bt'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
