// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "IterationCountConvergence.h"
#include <limits>

class FEProblemBase;

class FlowMechanicsSplitConvergence : public IterationCountConvergence
{
public:
  static InputParameters validParams();
  FlowMechanicsSplitConvergence(const InputParameters & parameters);
protected:
  MooseConvergenceStatus checkConvergenceInner(unsigned int iter) override;
  FEProblemBase & _problem;
  const Real _tolerance;
  unsigned int _last_step = std::numeric_limits<unsigned int>::max();
  unsigned int _last_iteration = std::numeric_limits<unsigned int>::max();
  Real _last_time = std::numeric_limits<Real>::infinity();
  MooseConvergenceStatus _last_status = MooseConvergenceStatus::ITERATING;
};
