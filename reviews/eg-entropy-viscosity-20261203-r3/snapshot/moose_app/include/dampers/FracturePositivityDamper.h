// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "GeneralDamper.h"

#include <optional>

class FracturePositivityDamper : public GeneralDamper
{
public:
  static InputParameters validParams();
  FracturePositivityDamper(const InputParameters & parameters);

  Real computeDamping(const NumericVector<Number> & solution,
                      const NumericVector<Number> & update) override;

private:
  std::vector<std::pair<unsigned int, Real>> _variables;
  std::optional<std::pair<unsigned int, unsigned int>> _saturation_variables;
  const Real _retained_fraction;
};
