// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "FractureProblem.h"

/** Export the initial assembled row before any Newton update. */
class FractureResidualExportProblem : public FractureProblem
{
public:
  static InputParameters validParams();
  FractureResidualExportProblem(const InputParameters & parameters);
  void computeJacobianSys(NonlinearImplicitSystem & system,
                          const NumericVector<Number> & solution,
                          SparseMatrix<Number> & jacobian) override;
private:
  const std::vector<NonlinearVariableName> _export_variables;
  const std::string _export_prefix;
  bool _exporting = false;
};
