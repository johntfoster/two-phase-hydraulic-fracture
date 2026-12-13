// SPDX-License-Identifier: Apache-2.0
#include "StaticEnergyLineSearch.h"
#include "FEProblemBase.h"
#include "MooseVariableFieldBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/petsc_nonlinear_solver.h"
#include <cmath>
#include <limits>
#include <set>

registerMooseObject("FourPhaseFractureApp", StaticEnergyLineSearch);

InputParameters
StaticEnergyLineSearch::validParams()
{
  auto p = GeneralUserObject::validParams();
  p.set<ExecFlagEnum>("execute_on") = EXEC_LINEAR;
  p.addClassDescription("Energy-controlled projected Newton search for zero-pressure static preparation.");
  p.addRequiredParam<PostprocessorName>("merit", "Reference merit integral, executing on CUSTOM.");
  p.addRangeCheckedParam<Real>("energy_scale", 1., "energy_scale > 0", "Common energy and row scale.");
  p.addRangeCheckedParam<Real>("armijo", 1e-4, "armijo > 0 & armijo < 1", "Sufficient decrease factor.");
  p.addRangeCheckedParam<unsigned int>("maximum_cuts", 24, "maximum_cuts > 0 & maximum_cuts <= 40",
                                      "Maximum halvings of the projected trial.");
  p.addRangeCheckedParam<unsigned int>("reverse_maximum_cuts", 8, "reverse_maximum_cuts > 0 & reverse_maximum_cuts <= 16",
      "Maximum halvings of a reversed Newton trial before the diagonal fallback.");
  p.addParam<bool>("reverse_input_for_control", false,
      "Numerical control only: reverse the supplied direction before testing recovery.");
  return p;
}

StaticEnergyLineSearch::StaticEnergyLineSearch(const InputParameters & p)
  : GeneralUserObject(p),
    _merit_name(getParam<PostprocessorName>("merit")),
    _scale(getParam<Real>("energy_scale")),
    _armijo(getParam<Real>("armijo")),
    _maximum_cuts(getParam<unsigned int>("maximum_cuts")),
    _reverse_maximum_cuts(getParam<unsigned int>("reverse_maximum_cuts")),
    _reverse_input_for_control(getParam<bool>("reverse_input_for_control"))
{
}

void
StaticEnergyLineSearch::install()
{
  auto & system = _fe_problem.getNonlinearSystemBase(0);
  if (system.automaticScaling())
    mooseError("Energy globalization requires uniform explicit row scaling.");
  std::set<std::string> names;
  for (const auto * variable : system.getVariables(0))
  {
    names.insert(variable->name());
    if (variable->scalingFactor() != _scale)
      mooseError("Every static variable must use the common energy_scale.");
  }
  if (names != std::set<std::string>{"ux", "uy", "d"} || _fe_problem.numNonlinearSystems() != 1)
    mooseError("This initializer requires only the displacement and damage equations.");
  auto * solver = libMesh::cast_ptr<libMesh::PetscNonlinearSolver<Number> *>(system.nonlinearSolver());
  SNES snes = solver->snes();
  SNESLineSearch line_search;
  LibmeshPetscCall(SNESGetLineSearch(snes, &line_search));
  LibmeshPetscCall(SNESLineSearchSetType(line_search, SNESLINESEARCHSHELL));
  LibmeshPetscCall(SNESLineSearchShellSetUserFunc(line_search, search, this));
}

void StaticEnergyLineSearch::initialSetup() { install(); }
void StaticEnergyLineSearch::execute() { install(); }

PetscErrorCode
StaticEnergyLineSearch::merit(SNES snes, Vec state, Vec residual, PetscReal & value)
{
  PetscFunctionBegin;
  PetscCall(SNESComputeFunction(snes, state, residual));
  PetscBool invalid;
  PetscCall(SNESGetFunctionDomainError(snes, &invalid));
  if (invalid)
    value = std::numeric_limits<PetscReal>::infinity();
  else
  {
    _fe_problem.computeUserObjectByName(EXEC_CUSTOM, Moose::POST_AUX, _merit_name);
    value = _scale * _fe_problem.getPostprocessorValueByName(_merit_name);
  }
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode
StaticEnergyLineSearch::search(SNESLineSearch line_search, void * context)
{
  PetscFunctionBegin;
  auto & self = *static_cast<StaticEnergyLineSearch *>(context);
  SNES snes;
  Vec X, F, Y, W, G, gradient, delta, diagonal;
  PetscCall(SNESLineSearchGetSNES(line_search, &snes));
  PetscCall(SNESLineSearchGetVecs(line_search, &X, &F, &Y, &W, &G));
  SNESLineSearchVIProjectFn * project = nullptr;
  PetscCall(SNESLineSearchGetVIFunctions(line_search, &project, nullptr, nullptr));
  PetscCheck(project, PetscObjectComm((PetscObject)snes), PETSC_ERR_SUP,
             "Energy search requires the supplied VI projection callback.");
  PetscCall(VecDuplicate(X, &gradient));
  PetscCall(VecDuplicate(X, &delta));
  PetscCall(VecDuplicate(X, &diagonal));
  PetscReal initial, value, work = 0., lambda = 1.;
  PetscCall(self.merit(snes, X, gradient, initial));
  PetscCheck(std::isfinite(initial), PetscObjectComm((PetscObject)snes), PETSC_ERR_FP,
             "Initial numerical merit is not finite.");
  const PetscReal allowance = 32 * std::numeric_limits<PetscReal>::epsilon() *
                              PetscMax(PetscAbsReal(initial), PETSC_SMALL);
  bool accepted = false, fallback = false, reversed = false;
  unsigned int cuts = 0;
  if (self._reverse_input_for_control)
    PetscCall(VecScale(Y, -1.));
  while (cuts <= self._maximum_cuts)
  {
    PetscCall(VecWAXPY(W, -lambda, Y, X));
    PetscCall(project(snes, W));
    PetscCall(VecWAXPY(delta, -1., X, W));
    PetscScalar product;
    PetscCall(VecDot(gradient, delta, &product));
    work = PetscRealPart(product);
    if (work >= 0. && !reversed && !fallback)
    {
      PetscCall(VecScale(Y, -1.));
      reversed = true;
      lambda = 1.;
      cuts = 0;
      continue;
    }
    if ((work >= 0. || (reversed && cuts > self._reverse_maximum_cuts)) && !fallback)
    {
      Mat jacobian;
      PetscCall(SNESGetJacobian(snes, &jacobian, nullptr, nullptr, nullptr));
      PetscCall(MatGetDiagonal(jacobian, diagonal));
      PetscCall(VecAbs(diagonal));
      PetscReal maximum;
      PetscCall(VecNorm(diagonal, NORM_INFINITY, &maximum));
      PetscCall(VecShift(diagonal, PetscMax(maximum * 1e-14, PETSC_SMALL)));
      PetscCall(VecPointwiseDivide(Y, gradient, diagonal));
      fallback = true;
      lambda = 1.;
      cuts = 0;
      continue;
    }
    if (work >= 0.)
      break;
    PetscCall(self.merit(snes, W, G, value));
    if (std::isfinite(value) && value <= initial + self._armijo * work + allowance &&
        value <= initial + allowance)
    {
      accepted = true;
      break;
    }
    lambda *= .5;
    ++cuts;
  }
  if (accepted)
  {
    PetscCall(PetscPrintf(PetscObjectComm((PetscObject)snes),
                         "STATIC_ENERGY_STEP old=%.17e new=%.17e work=%.17e lambda=%.17e cuts=%u fallback=%d\n",
                         (double)initial, (double)value, (double)work, (double)lambda, cuts, (int)fallback));
    PetscCall(PetscPrintf(PetscObjectComm((PetscObject)snes),
                         "STATIC_ENERGY_DIRECTION reversed=%d diagonal=%d control_flip=%d\n",
                         (int)reversed, (int)fallback, (int)self._reverse_input_for_control));
    PetscCall(VecWAXPY(Y, -1., W, X));
    PetscCall(VecCopy(W, X));
    PetscCall(VecCopy(G, F));
    PetscCall(SNESLineSearchSetLambda(line_search, lambda));
    PetscCall(SNESLineSearchSetReason(line_search, SNES_LINESEARCH_SUCCEEDED));
  }
  else
  {
    PetscReal restored;
    PetscCall(self.merit(snes, X, F, restored));
    PetscCall(VecCopy(X, W));
    PetscCall(SNESLineSearchSetReason(line_search, SNES_LINESEARCH_FAILED_REDUCT));
    PetscCall(PetscPrintf(PetscObjectComm((PetscObject)snes),
                         "STATIC_ENERGY_SEARCH_FAILED old=%.17e cuts=%u fallback=%d\n",
                         (double)initial, cuts, (int)fallback));
  }
  PetscCall(SNESLineSearchComputeNorms(line_search));
  PetscCall(VecDestroy(&gradient));
  PetscCall(VecDestroy(&delta));
  PetscCall(VecDestroy(&diagonal));
  PetscFunctionReturn(PETSC_SUCCESS);
}
