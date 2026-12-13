// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADScalarKernel.h"
class QuarterCircleExteriorData;

/// Negative norm term of eq:active-exterior-modal-row, assembled once globally.
class ADQuarterCircleExteriorModes : public ADScalarKernel
{
public:
  static InputParameters validParams();
  ADQuarterCircleExteriorModes(const InputParameters &);
protected:
  ADReal computeQpResidual() override;
  const QuarterCircleExteriorData & _exterior;
};
