// SPDX-License-Identifier: Apache-2.0
// Adapted from the pinned four-phase EG entropy-spread postprocessor.
#pragma once
#include "ElementPostprocessor.h"
class ReferenceEGEntropySpread : public ElementPostprocessor
{
public:
 static InputParameters validParams();
 ReferenceEGEntropySpread(const InputParameters &);
 void initialize() override;
 void execute() override;
 Real getValue() const override { return std::max(_max-_min,_floor); }
 void finalize() override;
 void threadJoin(const UserObject &) override;
private:
 const VariableValue & _S, & _Se;
 const Real _eps, _floor;
 Real _min, _max;
};
