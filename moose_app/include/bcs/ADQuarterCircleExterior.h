// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADIntegratedBC.h"
class QuarterCircleExteriorData;
class MooseVariableScalar;
class Function;

/// Field and reciprocal modal moment rows of eq:active-exterior-functional.
class ADQuarterCircleExterior : public ADIntegratedBC
{
public:
  static InputParameters validParams();
  ADQuarterCircleExterior(const InputParameters &);
  void computeResidual() override;
  void computeJacobian() override;
  void computeResidualAndJacobian() override;
  void computeOffDiagJacobian(unsigned int jvar) override;

protected:
  ADReal computeQpResidual() override;
  void modalResiduals();
  Real coefficient(unsigned int mode) const;
  const QuarterCircleExteriorData & _exterior;
  const unsigned int _component;
  const MooseVariableScalar * const _modal_var;
  const ADVariableValue & _amplitudes;
  const ADVariableValue * const _scalar_remote_pressure;
  const Function & _remote_pressure;
  const Function & _remote_stress_xx;
  const Function & _remote_stress_yy;
  std::vector<ADReal> _modal_residuals;
};
