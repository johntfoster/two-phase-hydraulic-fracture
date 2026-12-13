// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "SimplePredictor.h"

/** Replay a known first step to qualify field-based checkpoint conversion. */
class KGDSavedStatePredictor : public SimplePredictor
{
public:
  static InputParameters validParams();
  KGDSavedStatePredictor(const InputParameters & parameters);
  bool shouldApply() override;
  void apply(NumericVector<Number> & solution) override;
private:
  const FileName _source;
  const unsigned int _source_step;
};
