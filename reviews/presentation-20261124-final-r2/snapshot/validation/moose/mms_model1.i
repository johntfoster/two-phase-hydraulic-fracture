[Mesh]
 type = GeneratedMesh
 dim = 1
 nx = 4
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
 []
 [vg]
 []
 [vw]
 []
 [m_A]
 []
 [m_B]
 []
 [m_g]
 []
 [m_w]
 []
 [phi_A]
 []
 [phi_B]
 []
 [phi_g]
 []
 [phi_w]
 []
 [pE]
 []
 [pg]
 []
 [pw]
 []
 [tau]
 []
 [d]
 []
 [rate]
 []
[]
[Functions]
 [exact_u]
  type = ParsedFunction
  expression = '0.02*t*x + 0.025*x^2 + 0.1*x'
 []
 [load_u]
  type = ParsedFunction
  expression = '-0.01*t - 0.03'
 []
 [exact_vs]
  type = ParsedFunction
  expression = '0.01*t + 0.02*x + 0.03'
 []
 [load_vs]
  type = ParsedFunction
  expression = '0.0002*t + 0.0001*x - 0.12*(0.25 - 0.008*x)/(0.01*t + 0.015*x + 0.31) - 0.0024*(0.25 - 0.008*x)/(0.45 - 0.005*x) - 0.004*(0.25 - 0.008*x)*(0.003*x + 0.2)/(0.45 - 0.005*x)^2 - 1.1*(0.25 - 0.005*x)*(-0.58177641733144319*(0.01*t + 0.05*cos(pi*x) + 0.2)*sin(pi*x) + 0.020929236759202379*sin(pi*x)*cos(pi*x)/(0.02*t + 0.05*x + 1.1)^2 - 0.00033309914853676585*sin(pi*x)^2/(0.02*t + 0.05*x + 1.1)^3) + 0.046044320870245233*(0.25 - 0.005*x)*sin(pi*x)*cos(pi*x)/(0.02*t + 0.05*x + 1.1)^2 - 0.00073281812678088488*(0.25 - 0.005*x)*sin(pi*x)^2/(0.02*t + 0.05*x + 1.1)^3 + 0.24*(0.25 - 0.005*x)/(0.01*t - 0.02*x + 0.9) + (0.001*x + 0.005)*(-0.02*t - 0.05*x - 1.1)*(0.01*t + 0.02*x + 0.03) + (0.001*x + 0.005)*(0.004*t + 0.01*x + 0.22)*(0.015*t + 0.01*x - 0.01) + (0.001*x + 0.005)*(0.01*t + 0.02*x + 0.03)*(0.016*t + 0.04*x + 0.88) - 0.04*(0.003*x + 0.2)/(0.01*t + 0.01*x + 0.22) - 0.7*(0.01*x + 0.3)*(-0.87266462599716479*(0.01*t + 0.05*cos(pi*x) + 0.2)*sin(pi*x) + 0.013952824506134919*sin(pi*x)*cos(pi*x)/(0.02*t + 0.05*x + 1.1)^2 - 0.00022206609902451057*sin(pi*x)^2/(0.02*t + 0.05*x + 1.1)^3) + 0.019533954308588887*(0.01*x + 0.3)*sin(pi*x)*cos(pi*x)/(0.02*t + 0.05*x + 1.1)^2 - 0.0003108925386343148*(0.01*x + 0.3)*sin(pi*x)^2/(0.02*t + 0.05*x + 1.1)^3 - 0.3*(0.01*x + 0.3)/(0.01*t + 0.03*x + 0.8) + (0.01*(0.005*t - 0.01*x - 0.04)/(0.02*t + 0.05*x + 1.1) + 0.015)*(0.01*t + 0.015*x + 0.31) + (-0.015*(0.01*t - 0.035*x + 0.03)/(0.02*t + 0.05*x + 1.1) + 0.02)*(0.01*t + 0.01*x + 0.22) - 0.33333333333333333*(0.975*(-0.01*t - 0.05*cos(pi*x) + 0.8)^2 + 0.025)*(0.01*t - 0.02*x + 0.9)*(0.025*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^2.6666666666666667 - 0.3*(0.002*t + 0.005*x + 0.11)/(0.02*t + 0.05*x + 1.1)^1.6666666666666667 + 0.015/(0.02*t + 0.05*x + 1.1)^0.66666666666666667 - 0.09*log(t/50 + x/20 + 11/10)/(0.02*t + 0.05*x + 1.1)^2 + 0.09/(0.02*t + 0.05*x + 1.1)^2) + 0.0066666666666666667*(0.975*(-0.01*t - 0.05*cos(pi*x) + 0.8)^2 + 0.025)*(-0.3*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^1.6666666666666667 + 0.9*(0.02*t + 0.05*x + 1.1)^0.33333333333333333 + 1.8*log(t/50 + x/20 + 11/10)/(0.02*t + 0.05*x + 1.1)) - 0.5*(0.985*(-0.01*t - 0.05*cos(pi*x) + 0.8)^2 + 0.015)*(0.01*t + 0.03*x + 0.8)*(0.038888888888888889*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^2.6666666666666667 - 0.46666666666666667*(0.002*t + 0.005*x + 0.11)/(0.02*t + 0.05*x + 1.1)^1.6666666666666667 + 0.023333333333333333/(0.02*t + 0.05*x + 1.1)^0.66666666666666667 - 0.13*log(t/50 + x/20 + 11/10)/(0.02*t + 0.05*x + 1.1)^2 + 0.13/(0.02*t + 0.05*x + 1.1)^2) - 0.015*(0.985*(-0.01*t - 0.05*cos(pi*x) + 0.8)^2 + 0.015)*(-0.46666666666666667*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^1.6666666666666667 + 1.4*(0.02*t + 0.05*x + 1.1)^0.33333333333333333 + 2.6*log(t/50 + x/20 + 11/10)/(0.02*t + 0.05*x + 1.1)) - 0.10210176124166828*(-0.01*t - 0.05*cos(pi*x) + 0.8)*(0.01*t - 0.02*x + 0.9)*(-0.3*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^1.6666666666666667 + 0.9*(0.02*t + 0.05*x + 1.1)^0.33333333333333333 + 1.8*log(t/50 + x/20 + 11/10)/(0.02*t + 0.05*x + 1.1))*sin(pi*x) - 0.15472343818929732*(-0.01*t - 0.05*cos(pi*x) + 0.8)*(0.01*t + 0.03*x + 0.8)*(-0.46666666666666667*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^1.6666666666666667 + 1.4*(0.02*t + 0.05*x + 1.1)^0.33333333333333333 + 2.6*log(t/50 + x/20 + 11/10)/(0.02*t + 0.05*x + 1.1))*sin(pi*x) - 4.0*(0.01*t - 0.02*x + 0.9)*(0.06*(0.25 - 0.005*x)/(0.01*t - 0.02*x + 0.9)^2 + 0.05/(0.02*t + 0.05*x + 1.1)^2 - 0.015/(0.01*t - 0.02*x + 0.9)) - 5.0*(0.01*t + 0.01*x + 0.22)*(-0.008*(0.003*x + 0.2)/(0.01*t + 0.01*x + 0.22)^2 + 0.05/(0.02*t + 0.05*x + 1.1)^2 + 0.0024/(0.01*t + 0.01*x + 0.22)) - 6.6666666666666667*(0.01*t + 0.015*x + 0.31)*(-0.018*(0.25 - 0.008*x)/(0.01*t + 0.015*x + 0.31)^2 + 0.05/(0.02*t + 0.05*x + 1.1)^2 - 0.0096/(0.01*t + 0.015*x + 0.31)) - 5.0*(0.01*t + 0.03*x + 0.8)*(-0.06*(0.01*x + 0.3)/(0.01*t + 0.03*x + 0.8)^2 + 0.05/(0.02*t + 0.05*x + 1.1)^2 + 0.02/(0.01*t + 0.03*x + 0.8)) - 0.0092592592592592593*(0.01*t + 0.05*cos(pi*x) + 0.2)^2 + 0.0185 + 0.22/(0.02*t + 0.05*x + 1.1) - 2.7758262378063821e-6*sin(pi*x)^2/(0.02*t + 0.05*x + 1.1)^2 + 0.0064*(0.003*x + 0.2)/(0.45 - 0.005*x)'
 []
 [exact_vg]
  type = ParsedFunction
  expression = '0.02*t - 0.015*x + 0.06'
 []
 [load_vg]
  type = ParsedFunction
  expression = '0.00012*x + (-0.015*(0.01*t - 0.035*x + 0.03)/(0.02*t + 0.05*x + 1.1) + 0.02)*(0.01*t + 0.01*x + 0.22) + (0.01*t - 0.035*x + 0.03)*(0.02*t + 0.05*x + 1.1) + 0.008'
 []
 [exact_vw]
  type = ParsedFunction
  expression = '0.015*t + 0.01*x - 0.01'
 []
 [load_vw]
  type = ParsedFunction
  expression = '0.00016*x - (0.001*x + 0.005)*(0.004*t + 0.01*x + 0.22)*(-0.015*t - 0.01*x + (0.02*x + 0.02)/(0.02*t + 0.05*x + 1.1) + 0.01) + (0.01*(0.005*t - 0.01*x - 0.04)/(0.02*t + 0.05*x + 1.1) + 0.015)*(0.01*t + 0.015*x + 0.31) + (0.005*t - 0.01*x - 0.04)*(0.02*t + 0.05*x + 1.1) - 0.005'
 []
 [exact_m_A]
  type = ParsedFunction
  expression = '0.01*t + 0.03*x + 0.8'
 []
 [load_m_A]
  type = ParsedFunction
  expression = '-(0.001*x + 0.005)*(-0.02*t - 0.05*x - 1.1) + 0.01'
 []
 [exact_m_B]
  type = ParsedFunction
  expression = '0.01*t - 0.02*x + 0.9'
 []
 [load_m_B]
  type = ParsedFunction
  expression = '-(0.001*x + 0.005)*(0.016*t + 0.04*x + 0.88) + 0.01'
 []
 [exact_m_g]
  type = ParsedFunction
  expression = '0.01*t + 0.01*x + 0.22'
 []
 [load_m_g]
  type = ParsedFunction
  expression = '-0.05*(0.01*t - 0.035*x + 0.03)*(0.01*t + 0.01*x + 0.22)/(0.02*t + 0.05*x + 1.1)^2 + 0.01*(0.01*t - 0.035*x + 0.03)/(0.02*t + 0.05*x + 1.1) - 0.035*(0.01*t + 0.01*x + 0.22)/(0.02*t + 0.05*x + 1.1) + 0.01'
 []
 [exact_m_w]
  type = ParsedFunction
  expression = '0.01*t + 0.015*x + 0.31'
 []
 [load_m_w]
  type = ParsedFunction
  expression = '-(0.001*x + 0.005)*(0.004*t + 0.01*x + 0.22) - 0.05*(0.005*t - 0.01*x - 0.04)*(0.01*t + 0.015*x + 0.31)/(0.02*t + 0.05*x + 1.1)^2 + 0.015*(0.005*t - 0.01*x - 0.04)/(0.02*t + 0.05*x + 1.1) - 0.01*(0.01*t + 0.015*x + 0.31)/(0.02*t + 0.05*x + 1.1) + 0.01'
 []
 [exact_phi_A]
  type = ParsedFunction
  expression = '0.01*x + 0.3'
 []
 [load_phi_A]
  type = ParsedFunction
  expression = '(0.03*x + 0.2)*(0.02*t + 0.05*x + 1.1) + 5.0*(2.0*(0.02*t + 0.05*x + 1.1)/(0.01*t + 0.03*x + 0.8) - 1/(0.01*x + 0.3))*(0.01*t + 0.03*x + 0.8) + 0.7*(2.7777777777777778*(0.01*t + 0.05*cos(pi*x) + 0.2)^2 + 0.0022206609902451057*sin(pi*x)^2/(0.02*t + 0.05*x + 1.1)^2)*(0.02*t + 0.05*x + 1.1)'
 []
 [exact_phi_B]
  type = ParsedFunction
  expression = '0.25 - 0.005*x'
 []
 [load_phi_B]
  type = ParsedFunction
  expression = '(0.03*x + 0.2)*(0.02*t + 0.05*x + 1.1) + 4.0*(3.0*(0.02*t + 0.05*x + 1.1)/(0.01*t - 0.02*x + 0.9) - 1/(0.25 - 0.005*x))*(0.01*t - 0.02*x + 0.9) + 1.1*(1.8518518518518519*(0.01*t + 0.05*cos(pi*x) + 0.2)^2 + 0.0033309914853676585*sin(pi*x)^2/(0.02*t + 0.05*x + 1.1)^2)*(0.02*t + 0.05*x + 1.1)'
 []
 [exact_phi_g]
  type = ParsedFunction
  expression = '0.003*x + 0.2'
 []
 [load_phi_g]
  type = ParsedFunction
  expression = '(0.03*x + 0.2)*(0.02*t + 0.05*x + 1.1) + 5.0*(0.8*(0.02*t + 0.05*x + 1.1)/(0.01*t + 0.01*x + 0.22) - 1/(0.003*x + 0.2))*(0.01*t + 0.01*x + 0.22) + (0.02*t + 0.05*x + 1.1)*(0.8*(0.25 - 0.008*x)/(0.45 - 0.005*x) - 0.8*(0.25 - 0.008*x)*(0.003*x + 0.2)/(0.45 - 0.005*x)^2 + 0.3)'
 []
 [exact_phi_w]
  type = ParsedFunction
  expression = '0.25 - 0.008*x'
 []
 [load_phi_w]
  type = ParsedFunction
  expression = '(0.03*x + 0.2)*(0.02*t + 0.05*x + 1.1) + 6.6666666666666667*(1.2*(0.02*t + 0.05*x + 1.1)/(0.01*t + 0.015*x + 0.31) - 1/(0.25 - 0.008*x))*(0.01*t + 0.015*x + 0.31) + (0.02*t + 0.05*x + 1.1)*(-0.8*(0.25 - 0.008*x)*(0.003*x + 0.2)/(0.45 - 0.005*x)^2 + 0.3 + 0.8*(0.003*x + 0.2)/(0.45 - 0.005*x))'
 []
 [exact_pE]
  type = ParsedFunction
  expression = '0.03*x + 0.2'
 []
 [load_pE]
  type = ParsedFunction
  expression = '0'
 []
 [exact_pg]
  type = ParsedFunction
  expression = '0.04*x + 0.7'
 []
 [load_pg]
  type = ParsedFunction
  expression = '0.04*x + 4.7 - 5.0*(0.01*t + 0.01*x + 0.22)/((0.003*x + 0.2)*(0.02*t + 0.05*x + 1.1))'
 []
 [exact_pw]
  type = ParsedFunction
  expression = '0.6 - 0.02*x'
 []
 [load_pw]
  type = ParsedFunction
  expression = '-0.02*x + 8.6 - 6.6666666666666667*(0.01*t + 0.015*x + 0.31)/((0.25 - 0.008*x)*(0.02*t + 0.05*x + 1.1))'
 []
 [exact_tau]
  type = ParsedFunction
  expression = '0.005*t + 0.01*x^2 + 0.02*x'
 []
 [load_tau]
  type = ParsedFunction
  expression = '0.005 - 0.5*(0.01*t + 0.02*x + 0.03)^2'
 []
 [exact_d]
  type = ParsedFunction
  expression = '0.01*t + 0.05*cos(pi*x) + 0.2'
 []
 [load_d]
  type = ParsedFunction
  expression = '4.0740740740740741*(0.25 - 0.005*x)*(0.01*t + 0.05*cos(pi*x) + 0.2)*(0.02*t + 0.05*x + 1.1) + 0.14656362535617698*(0.25 - 0.005*x)*cos(pi*x)/(0.02*t + 0.05*x + 1.1) - 0.0023326325452904215*(0.25 - 0.005*x)*sin(pi*x)/(0.02*t + 0.05*x + 1.1)^2 + 3.8888888888888889*(0.01*x + 0.3)*(0.01*t + 0.05*cos(pi*x) + 0.2)*(0.02*t + 0.05*x + 1.1) + 0.062178507726862959*(0.01*x + 0.3)*cos(pi*x)/(0.02*t + 0.05*x + 1.1) - 0.00098960168588078487*(0.01*x + 0.3)*sin(pi*x)/(0.02*t + 0.05*x + 1.1)^2 + 0.33333333333333333*(0.01*t - 0.02*x + 0.9)*(0.0195*t + 0.0975*cos(pi*x) - 1.56)*(0.45*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^0.66666666666666667 + 0.9*log(t/50 + x/20 + 11/10)^2 - 1.35) + 0.5*(0.01*t + 0.03*x + 0.8)*(0.0197*t + 0.0985*cos(pi*x) - 1.576)*(0.7*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^0.66666666666666667 + 1.3*log(t/50 + x/20 + 11/10)^2 - 2.1) + 0.006 - 3.5342917352885174e-5*sin(pi*x)/(0.02*t + 0.05*x + 1.1)'
 []
 [exact_rate]
  type = ParsedFunction
  expression = '0.001*x + 0.005'
 []
 [load_rate]
  type = ParsedFunction
  expression = '0.001*x + 0.128*(0.25 - 0.008*x)*(0.02*t + 0.05*x + 1.1)/(0.01*t + 0.015*x + 0.31) + 0.768*(0.25 - 0.005*x)*(0.02*t + 0.05*x + 1.1)/(0.01*t - 0.02*x + 0.9) - 0.8*(0.01*x + 0.3)*(0.02*t + 0.05*x + 1.1)/(0.01*t + 0.03*x + 0.8) + 0.10666666666666667*(-1.2*(0.25 - 0.008*x)*(0.02*t + 0.05*x + 1.1)/(0.01*t + 0.015*x + 0.31)^2 + 1/(0.01*t + 0.015*x + 0.31))*(0.01*t + 0.015*x + 0.31) + 0.256*(-3.0*(0.25 - 0.005*x)*(0.02*t + 0.05*x + 1.1)/(0.01*t - 0.02*x + 0.9)^2 + 1/(0.01*t - 0.02*x + 0.9))*(0.01*t - 0.02*x + 0.9) - 0.4*(-2.0*(0.01*x + 0.3)*(0.02*t + 0.05*x + 1.1)/(0.01*t + 0.03*x + 0.8)^2 + 1/(0.01*t + 0.03*x + 0.8))*(0.01*t + 0.03*x + 0.8) + 0.021333333333333333*(0.975*(-0.01*t - 0.05*cos(pi*x) + 0.8)^2 + 0.025)*(0.45*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^0.66666666666666667 + 0.9*log(t/50 + x/20 + 11/10)^2 - 1.35) - 0.04*(0.985*(-0.01*t - 0.05*cos(pi*x) + 0.8)^2 + 0.015)*(0.7*((0.02*t + 0.05*x + 1.1)^2 + 2.0)/(0.02*t + 0.05*x + 1.1)^0.66666666666666667 + 1.3*log(t/50 + x/20 + 11/10)^2 - 2.1) - 0.008*(0.005*t - 0.01*x - 0.04)^2 + 0.016*(0.005*t - 0.01*x - 0.04)*(-0.01*t - 0.02*x + (0.02*x + 0.02)/(0.02*t + 0.05*x + 1.1) - 0.03) + 0.10666666666666667*log(5*(t/100 + 3*x/200 + 31/100)/(6*(1/4 - x/125)*(t/50 + x/20 + 11/10))) + 0.256*log((t/100 - x/50 + 9/10)/(3*(1/4 - x/200)*(t/50 + x/20 + 11/10))) - 0.4*log((t/100 + 3*x/100 + 4/5)/(2*(x/100 + 3/10)*(t/50 + x/20 + 11/10))) + 0.042333333333333333'
 []
[]
[ICs]
 [init_u]
  type = FunctionIC
  variable = u
  function = exact_u
 []
 [init_vs]
  type = FunctionIC
  variable = vs
  function = exact_vs
 []
 [init_vg]
  type = FunctionIC
  variable = vg
  function = exact_vg
 []
 [init_vw]
  type = FunctionIC
  variable = vw
  function = exact_vw
 []
 [init_m_A]
  type = FunctionIC
  variable = m_A
  function = exact_m_A
 []
 [init_m_B]
  type = FunctionIC
  variable = m_B
  function = exact_m_B
 []
 [init_m_g]
  type = FunctionIC
  variable = m_g
  function = exact_m_g
 []
 [init_m_w]
  type = FunctionIC
  variable = m_w
  function = exact_m_w
 []
 [init_phi_A]
  type = FunctionIC
  variable = phi_A
  function = exact_phi_A
 []
 [init_phi_B]
  type = FunctionIC
  variable = phi_B
  function = exact_phi_B
 []
 [init_phi_g]
  type = FunctionIC
  variable = phi_g
  function = exact_phi_g
 []
 [init_phi_w]
  type = FunctionIC
  variable = phi_w
  function = exact_phi_w
 []
 [init_pE]
  type = FunctionIC
  variable = pE
  function = exact_pE
 []
 [init_pg]
  type = FunctionIC
  variable = pg
  function = exact_pg
 []
 [init_pw]
  type = FunctionIC
  variable = pw
  function = exact_pw
 []
 [init_tau]
  type = FunctionIC
  variable = tau
  function = exact_tau
 []
 [init_d]
  type = FunctionIC
  variable = d
  function = exact_d
 []
 [init_rate]
  type = FunctionIC
  variable = rate
  function = exact_rate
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
  forcing = load_u
 []
 [row_vs]
  type = FourPhaseRow1D
  variable = vs
  row = 1
  forcing = load_vs
 []
 [row_vg]
  type = FourPhaseRow1D
  variable = vg
  row = 2
  forcing = load_vg
 []
 [row_vw]
  type = FourPhaseRow1D
  variable = vw
  row = 3
  forcing = load_vw
 []
 [row_m_A]
  type = FourPhaseRow1D
  variable = m_A
  row = 4
  forcing = load_m_A
 []
 [row_m_B]
  type = FourPhaseRow1D
  variable = m_B
  row = 5
  forcing = load_m_B
 []
 [row_m_g]
  type = FourPhaseRow1D
  variable = m_g
  row = 6
  forcing = load_m_g
 []
 [row_m_w]
  type = FourPhaseRow1D
  variable = m_w
  row = 7
  forcing = load_m_w
 []
 [row_phi_A]
  type = FourPhaseRow1D
  variable = phi_A
  row = 8
  forcing = load_phi_A
 []
 [row_phi_B]
  type = FourPhaseRow1D
  variable = phi_B
  row = 9
  forcing = load_phi_B
 []
 [row_phi_g]
  type = FourPhaseRow1D
  variable = phi_g
  row = 10
  forcing = load_phi_g
 []
 [row_phi_w]
  type = FourPhaseRow1D
  variable = phi_w
  row = 11
  forcing = load_phi_w
 []
 [row_pE]
  type = FourPhaseRow1D
  variable = pE
  row = 12
  forcing = load_pE
 []
 [row_pg]
  type = FourPhaseRow1D
  variable = pg
  row = 13
  forcing = load_pg
 []
 [row_pw]
  type = FourPhaseRow1D
  variable = pw
  row = 14
  forcing = load_pw
 []
 [row_tau]
  type = FourPhaseRow1D
  variable = tau
  row = 15
  forcing = load_tau
 []
 [row_d]
  type = FourPhaseRow1D
  variable = d
  row = 16
  forcing = load_d
 []
 [row_rate]
  type = FourPhaseRow1D
  variable = rate
  row = 17
  forcing = load_rate
 []
[]
[BCs]
 [bc_u]
  type = FunctionDirichletBC
  variable = u
  boundary = 'left right'
  function = exact_u
 []
 [bc_vs]
  type = FunctionDirichletBC
  variable = vs
  boundary = 'left right'
  function = exact_vs
 []
 [bc_vg]
  type = FunctionDirichletBC
  variable = vg
  boundary = 'left right'
  function = exact_vg
 []
 [bc_vw]
  type = FunctionDirichletBC
  variable = vw
  boundary = 'left right'
  function = exact_vw
 []
 [bc_m_A]
  type = FunctionDirichletBC
  variable = m_A
  boundary = 'left right'
  function = exact_m_A
 []
 [bc_m_B]
  type = FunctionDirichletBC
  variable = m_B
  boundary = 'left right'
  function = exact_m_B
 []
 [bc_m_g]
  type = FunctionDirichletBC
  variable = m_g
  boundary = 'left right'
  function = exact_m_g
 []
 [bc_m_w]
  type = FunctionDirichletBC
  variable = m_w
  boundary = 'left right'
  function = exact_m_w
 []
 [bc_phi_A]
  type = FunctionDirichletBC
  variable = phi_A
  boundary = 'left right'
  function = exact_phi_A
 []
 [bc_phi_B]
  type = FunctionDirichletBC
  variable = phi_B
  boundary = 'left right'
  function = exact_phi_B
 []
 [bc_phi_g]
  type = FunctionDirichletBC
  variable = phi_g
  boundary = 'left right'
  function = exact_phi_g
 []
 [bc_phi_w]
  type = FunctionDirichletBC
  variable = phi_w
  boundary = 'left right'
  function = exact_phi_w
 []
 [bc_pE]
  type = FunctionDirichletBC
  variable = pE
  boundary = 'left right'
  function = exact_pE
 []
 [bc_pg]
  type = FunctionDirichletBC
  variable = pg
  boundary = 'left right'
  function = exact_pg
 []
 [bc_pw]
  type = FunctionDirichletBC
  variable = pw
  boundary = 'left right'
  function = exact_pw
 []
 [bc_tau]
  type = FunctionDirichletBC
  variable = tau
  boundary = 'left right'
  function = exact_tau
 []
 [bc_d]
  type = FunctionDirichletBC
  variable = d
  boundary = 'left right'
  function = exact_d
 []
 [bc_rate]
  type = FunctionDirichletBC
  variable = rate
  boundary = 'left right'
  function = exact_rate
 []
[]
[Postprocessors]
 [error_u]
  type = ElementL2Error
  variable = u
  function = exact_u
 []
 [error_vs]
  type = ElementL2Error
  variable = vs
  function = exact_vs
 []
 [error_vg]
  type = ElementL2Error
  variable = vg
  function = exact_vg
 []
 [error_vw]
  type = ElementL2Error
  variable = vw
  function = exact_vw
 []
 [error_m_A]
  type = ElementL2Error
  variable = m_A
  function = exact_m_A
 []
 [error_m_B]
  type = ElementL2Error
  variable = m_B
  function = exact_m_B
 []
 [error_m_g]
  type = ElementL2Error
  variable = m_g
  function = exact_m_g
 []
 [error_m_w]
  type = ElementL2Error
  variable = m_w
  function = exact_m_w
 []
 [error_phi_A]
  type = ElementL2Error
  variable = phi_A
  function = exact_phi_A
 []
 [error_phi_B]
  type = ElementL2Error
  variable = phi_B
  function = exact_phi_B
 []
 [error_phi_g]
  type = ElementL2Error
  variable = phi_g
  function = exact_phi_g
 []
 [error_phi_w]
  type = ElementL2Error
  variable = phi_w
  function = exact_phi_w
 []
 [error_pE]
  type = ElementL2Error
  variable = pE
  function = exact_pE
 []
 [error_pg]
  type = ElementL2Error
  variable = pg
  function = exact_pg
 []
 [error_pw]
  type = ElementL2Error
  variable = pw
  function = exact_pw
 []
 [error_tau]
  type = ElementL2Error
  variable = tau
  function = exact_tau
 []
 [error_d]
  type = ElementL2Error
  variable = d
  function = exact_d
 []
 [error_rate]
  type = ElementL2Error
  variable = rate
  function = exact_rate
 []
[]
[Executioner]
 type = Transient
 solve_type = NEWTON
 scheme = implicit-euler
 dt = .001
 end_time = .01
 nl_abs_tol = 1e-11
 nl_rel_tol = 1e-11
 l_tol = 1e-12
 petsc_options_iname = '-pc_type -pc_factor_mat_solver_type'
 petsc_options_value = 'lu mumps'
[]
[Outputs]
 csv = true
[]
