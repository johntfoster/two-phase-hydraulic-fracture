// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADDGKernel.h"
class ADEGEntropyDiffusionFace : public ADDGKernel
{
public:
 static InputParameters validParams();
 ADEGEntropyDiffusionFace(const InputParameters &);
protected:
 ADReal computeQpResidual(Moose::DGResidualType) override;
 const ADVariableGradient & _gradient, & _neighbor_gradient;
 const ADVariableValue & _increment, & _neighbor_increment;
 const VariableValue & _viscosity, & _neighbor_viscosity;
 const ADMaterialProperty<Real> & _density, & _neighbor_density;
 const Real _penalty;
};
