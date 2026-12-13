// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADIntegratedBC.h"
#include "RankTwoTensor.h"

/// Field and face-constant constraint rows in sec:active-normal-flow-boundary.
class ADPhaseNoNormalFlow : public ADIntegratedBC
{
public:
  static InputParameters validParams();
  ADPhaseNoNormalFlow(const InputParameters &);
  void computeResidual() override;
  void computeJacobian() override;
  void computeResidualAndJacobian() override;
  void computeOffDiagJacobian(unsigned int jvar) override;

protected:
  ADReal computeQpResidual() override;
  void constraintResiduals();
  const unsigned int _component;
  const bool _relative_volume_flux_form;
  const MooseVariable & _multiplier;
  const ADVariableValue & _lambda;
  const VariablePhiValue & _lambda_test;
  const ADMaterialProperty<Real> & _pressure;
  const ADMaterialProperty<Real> & _jacobian;
  const ADMaterialProperty<RankTwoTensor> & _inverse;
  const ADMaterialProperty<Real> * const _fraction;
  const ADMaterialProperty<RealVectorValue> & _negative_volume_flux;
  std::vector<ADReal> _constraint_residuals;
};
