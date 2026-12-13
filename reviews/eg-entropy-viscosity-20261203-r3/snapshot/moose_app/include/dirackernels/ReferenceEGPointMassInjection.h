// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "DiracKernel.h"
#include "ReferenceEGPointMassSource.h"
class ReferenceEGPointMassInjection : public DiracKernel
{
public:
  static InputParameters validParams();
  ReferenceEGPointMassInjection(const InputParameters &);
  void addPoints() override;
protected:
  Real computeQpResidual() override;
  const ReferenceEGPointMassSource & _source;
};
