// SPDX-License-Identifier: Apache-2.0
#include "FractureLateJacobianProbeProblem.h"

registerMooseObject("FourPhaseFractureApp", FractureLateJacobianProbeProblem);

InputParameters
FractureLateJacobianProbeProblem::validParams()
{
  auto p = FractureJacobianProbeProblem::validParams();
  p.addClassDescription("Runs the existing directional action check at a selected Jacobian assembly.");
  p.addRangeCheckedParam<unsigned int>("probe_jacobian_number", 1,
      "probe_jacobian_number > 0", "One-based Jacobian assembly call at which to diagnose and terminate.");
  return p;
}

FractureLateJacobianProbeProblem::FractureLateJacobianProbeProblem(const InputParameters & p)
  : FractureJacobianProbeProblem(p),
    _requested_jacobian(getParam<unsigned int>("probe_jacobian_number"))
{
}

void
FractureLateJacobianProbeProblem::computeJacobianSys(NonlinearImplicitSystem & system,
                                                    const NumericVector<Number> & solution,
                                                    SparseMatrix<Number> & jacobian)
{
  ++_jacobian_calls;
  if (_jacobian_calls < _requested_jacobian)
    FractureProblem::computeJacobianSys(system, solution, jacobian);
  else
  {
    mooseInfo("LATE_JACOBIAN_TRIGGER jacobian_call=", _jacobian_calls);
    FractureJacobianProbeProblem::computeJacobianSys(system, solution, jacobian);
  }
}
