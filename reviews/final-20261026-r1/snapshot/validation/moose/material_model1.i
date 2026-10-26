[Mesh]
 type = GeneratedMesh
 dim = 1
 nx = 1
[]
[GlobalParams]
 u = u
 vs = vs
 vg = vg
 vw = vw
 m_A = m_A
 m_B = m_B
 m_g = m_g
 m_w = m_w
 phi_A = phi_A
 phi_B = phi_B
 phi_g = phi_g
 phi_w = phi_w
 pE = pE
 pg = pg
 pw = pw
 tau = tau
 d = d
 rate = rate
 nu = '-1 .8 0 .2'
 kinetic = .08
 beta = .6
[]
[Variables]
 [u]
 []
 [vs]
  initial_condition = 0
 []
 [vg]
  initial_condition = 0
 []
 [vw]
  initial_condition = 0
 []
 [m_A]
  initial_condition = 0.82620000000000005
 []
 [m_B]
  initial_condition = 1.0293750000000002
 []
 [m_g]
  initial_condition = 0.25633333333333336
 []
 [m_w]
  initial_condition = 0.43831249999999999
 []
 [phi_A]
  initial_condition = 0.29999999999999999
 []
 [phi_B]
  initial_condition = 0.25
 []
 [phi_g]
  initial_condition = 0.20000000000000001
 []
 [phi_w]
  initial_condition = 0.25
 []
 [pE]
  initial_condition = 0.20000000000000001
 []
 [pg]
  initial_condition = 0.74691358024691357
 []
 [pw]
  initial_condition = 0.65802469135802466
 []
 [tau]
  initial_condition = 0
 []
 [d]
 []
 [rate]
  initial_condition = 0.00059272902695617802
 []
[]
[Functions]
 [damage_probe]
  type = ParsedFunction
  expression = '0.2+0.1*x'
 []
 [displacement]
  type = ParsedFunction
  expression = '0.35*x'
 []
[]
[ICs]
 [d_ic]
  type = FunctionIC
  variable = d
  function = damage_probe
 []
 [u_ic]
  type = FunctionIC
  variable = u
  function = displacement
 []
[]
[Materials]
 [energy]
  type = FourPhaseEnergy1D
  model = 1
 []
[]
[Kernels]
 [row_u]
  type = FourPhaseRow1D
  variable = u
  row = 0
 []
 [row_vs]
  type = FourPhaseRow1D
  variable = vs
  row = 1
 []
 [row_vg]
  type = FourPhaseRow1D
  variable = vg
  row = 2
 []
 [row_vw]
  type = FourPhaseRow1D
  variable = vw
  row = 3
 []
 [row_m_A]
  type = FourPhaseRow1D
  variable = m_A
  row = 4
 []
 [row_m_B]
  type = FourPhaseRow1D
  variable = m_B
  row = 5
 []
 [row_m_g]
  type = FourPhaseRow1D
  variable = m_g
  row = 6
 []
 [row_m_w]
  type = FourPhaseRow1D
  variable = m_w
  row = 7
 []
 [row_phi_A]
  type = FourPhaseRow1D
  variable = phi_A
  row = 8
 []
 [row_phi_B]
  type = FourPhaseRow1D
  variable = phi_B
  row = 9
 []
 [row_phi_g]
  type = FourPhaseRow1D
  variable = phi_g
  row = 10
 []
 [row_phi_w]
  type = FourPhaseRow1D
  variable = phi_w
  row = 11
 []
 [row_pE]
  type = FourPhaseRow1D
  variable = pE
  row = 12
 []
 [row_pg]
  type = FourPhaseRow1D
  variable = pg
  row = 13
 []
 [row_pw]
  type = FourPhaseRow1D
  variable = pw
  row = 14
 []
 [row_tau]
  type = FourPhaseRow1D
  variable = tau
  row = 15
 []
 [row_d]
  type = FourPhaseRow1D
  variable = d
  row = 16
 []
 [row_rate]
  type = FourPhaseRow1D
  variable = rate
  row = 17
 []
[]
[BCs]
 [fix_u]
  type = FunctionDirichletBC
  variable = u
  boundary = 'left right'
  function = displacement
 []
 [fix_vs]
  type = DirichletBC
  variable = vs
  boundary = 'left right'
  value = 0
 []
 [fix_vg]
  type = DirichletBC
  variable = vg
  boundary = 'left right'
  value = 0
 []
 [fix_vw]
  type = DirichletBC
  variable = vw
  boundary = 'left right'
  value = 0
 []
[]
[AuxVariables]
 [bounds_dummy]
  order = FIRST
  family = LAGRANGE
 []
[]
[Bounds]
 [damage_lower]
  type = VariableOldValueBounds
  variable = bounds_dummy
  bounded_variable = d
  bound_type = lower
 []
 [damage_upper]
  type = ConstantBounds
  variable = bounds_dummy
  bounded_variable = d
  bound_type = upper
  bound_value = 1
 []
[]
[Postprocessors]
 [probe_energy]
  type = ADElementIntegralMaterialProperty
  mat_prop = energy
  execute_on = INITIAL
 []
 [probe_P11]
  type = ADElementIntegralMaterialProperty
  mat_prop = P11
  execute_on = INITIAL
 []
 [probe_damage_force]
  type = ADElementIntegralMaterialProperty
  mat_prop = damage_force
  execute_on = INITIAL
 []
 [probe_microstress]
  type = ADElementIntegralMaterialProperty
  mat_prop = microstress
  execute_on = INITIAL
 []
 [probe_mu_A]
  type = ADElementIntegralMaterialProperty
  mat_prop = mu_A
  execute_on = INITIAL
 []
 [probe_mu_B]
  type = ADElementIntegralMaterialProperty
  mat_prop = mu_B
  execute_on = INITIAL
 []
 [probe_mu_g]
  type = ADElementIntegralMaterialProperty
  mat_prop = mu_g
  execute_on = INITIAL
 []
 [probe_mu_w]
  type = ADElementIntegralMaterialProperty
  mat_prop = mu_w
  execute_on = INITIAL
 []
 [probe_fraction_A]
  type = ADElementIntegralMaterialProperty
  mat_prop = fraction_A
  execute_on = INITIAL
 []
 [probe_fraction_B]
  type = ADElementIntegralMaterialProperty
  mat_prop = fraction_B
  execute_on = INITIAL
 []
 [probe_fraction_g]
  type = ADElementIntegralMaterialProperty
  mat_prop = fraction_g
  execute_on = INITIAL
 []
 [probe_fraction_w]
  type = ADElementIntegralMaterialProperty
  mat_prop = fraction_w
  execute_on = INITIAL
 []
 [u_avg]
  type = ElementAverageValue
  variable = u
 []
 [vs_avg]
  type = ElementAverageValue
  variable = vs
 []
 [vg_avg]
  type = ElementAverageValue
  variable = vg
 []
 [vw_avg]
  type = ElementAverageValue
  variable = vw
 []
 [m_A_avg]
  type = ElementAverageValue
  variable = m_A
 []
 [m_B_avg]
  type = ElementAverageValue
  variable = m_B
 []
 [m_g_avg]
  type = ElementAverageValue
  variable = m_g
 []
 [m_w_avg]
  type = ElementAverageValue
  variable = m_w
 []
 [phi_A_avg]
  type = ElementAverageValue
  variable = phi_A
 []
 [phi_B_avg]
  type = ElementAverageValue
  variable = phi_B
 []
 [phi_g_avg]
  type = ElementAverageValue
  variable = phi_g
 []
 [phi_w_avg]
  type = ElementAverageValue
  variable = phi_w
 []
 [pE_avg]
  type = ElementAverageValue
  variable = pE
 []
 [pg_avg]
  type = ElementAverageValue
  variable = pg
 []
 [pw_avg]
  type = ElementAverageValue
  variable = pw
 []
 [tau_avg]
  type = ElementAverageValue
  variable = tau
 []
 [d_avg]
  type = ElementAverageValue
  variable = d
 []
 [rate_avg]
  type = ElementAverageValue
  variable = rate
 []
[]
[Executioner]
 type = Transient
 solve_type = NEWTON
 scheme = implicit-euler
 dt = .025
 end_time = 1
 nl_abs_tol = 1e-11
 nl_rel_tol = 1e-11
 l_tol = 1e-12
 petsc_options_iname = '-snes_type -pc_type -pc_factor_mat_solver_type'
 petsc_options_value = 'vinewtonrsls lu mumps'
[]
[Outputs]
 csv = true
 execute_on = 'INITIAL TIMESTEP_END'
[]
