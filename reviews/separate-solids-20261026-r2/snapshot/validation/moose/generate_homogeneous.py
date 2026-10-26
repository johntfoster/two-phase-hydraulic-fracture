#!/usr/bin/env python3
"""Generate the finite-strain homogeneous four-phase MOOSE benchmark."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from homogeneous_reference import M0,state
NAMES=['u','vs','vg','vw','m_A','m_B','m_g','m_w','phi_A','phi_B','phi_g','phi_w','pE','pg','pw','tau','d','rate']
def deck(model):
 a=state('I' if model==1 else 'II',0,0)
 init=dict(zip(NAMES,[0,0,0,0,*M0,.3,.25,.2,.25,.2,.2+.3+.8*(5/9)**2,.2+.3+.8*(4/9)**2,0,0,a['rate']]))
 s='[Mesh]\n type = GeneratedMesh\n dim = 1\n nx = 1\n[]\n[GlobalParams]\n'
 s+=''.join(f' {n} = {n}\n' for n in NAMES)+' nu = \'-1 .8 0 .2\'\n kinetic = .08\n beta = .6\n[]\n[Variables]\n'
 s+=''.join((f' [{n}]\n  initial_condition = {init[n]:.17g}\n []\n' if n!='u' else ' [u]\n []\n') for n in NAMES)+'[]\n'
 s+='[Functions]\n [displacement]\n  type = ParsedFunction\n  expression = \'0.35*x\'\n []\n[]\n[ICs]\n [u_ic]\n  type = FunctionIC\n  variable = u\n  function = displacement\n []\n[]\n'
 s+='[Materials]\n [energy]\n  type = FourPhaseEnergy1D\n  model = '+str(model)+'\n []\n[]\n[Kernels]\n'
 s+=''.join(f' [row_{n}]\n  type = FourPhaseRow1D\n  variable = {n}\n  row = {i}\n []\n' for i,n in enumerate(NAMES))+'[]\n[BCs]\n'
 for n in ['u','vs','vg','vw']:
  s+=f' [fix_{n}]\n  type = '+('FunctionDirichletBC' if n=='u' else 'DirichletBC')+f'\n  variable = {n}\n  boundary = \'left right\'\n'
  s+='  function = displacement\n' if n=='u' else '  value = 0\n'
  s+=' []\n'
 s+='[]\n[AuxVariables]\n [bounds_dummy]\n  order = FIRST\n  family = LAGRANGE\n []\n[]\n[Bounds]\n [damage_lower]\n  type = VariableOldValueBounds\n  variable = bounds_dummy\n  bounded_variable = d\n  bound_type = lower\n []\n [damage_upper]\n  type = ConstantBounds\n  variable = bounds_dummy\n  bounded_variable = d\n  bound_type = upper\n  bound_value = 1\n []\n[]\n'
 s+='[Postprocessors]\n'+''.join(f' [{n}_avg]\n  type = ElementAverageValue\n  variable = {n}\n []\n' for n in NAMES)+'[]\n'
 s+='[Executioner]\n type = Transient\n solve_type = NEWTON\n scheme = implicit-euler\n dt = .025\n end_time = 1\n nl_abs_tol = 1e-11\n nl_rel_tol = 1e-11\n l_tol = 1e-12\n petsc_options_iname = \'-snes_type -pc_type -pc_factor_mat_solver_type\'\n petsc_options_value = \'vinewtonrsls lu mumps\'\n[]\n[Outputs]\n csv = true\n execute_on = \'INITIAL TIMESTEP_END\'\n[]\n'
 return s
if __name__=='__main__':
 for model in [1,2]: Path(__file__).with_name(f'homogeneous_model{model}.i').write_text(deck(model))
