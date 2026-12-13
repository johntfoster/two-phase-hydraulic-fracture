// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "FlowMechanicsSplitConvergence.h"
#include "libmesh/numeric_vector.h"
#include <memory>
#include <vector>

class DamageProjectedAcceleratedSplitConvergence : public FlowMechanicsSplitConvergence
{
public:
  static InputParameters validParams();
  DamageProjectedAcceleratedSplitConvergence(const InputParameters & parameters);
protected:
  MooseConvergenceStatus checkConvergenceInner(unsigned int iter) override;
  Real originalNorm();
  void projectDamage(libMesh::NumericVector<Number> & state);
  void saveIterate();
  std::vector<std::unique_ptr<libMesh::NumericVector<Number>>> _previous_increment;
  Real _omega = 1.;
};
