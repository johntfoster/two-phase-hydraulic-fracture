// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADDiracKernel.h"
#include "ReferenceEGPointMassSource.h"

class ADReferenceEGPointVolumeInjection : public ADDiracKernel
{
public:
  static InputParameters validParams();
  ADReferenceEGPointVolumeInjection(const InputParameters &);
  void addPoints() override;

protected:
  ADReal computeQpResidual() override;
  const ReferenceEGPointMassSource & _reference_mass_source;
  const ADMaterialProperty<Real> & _density;
  const Real _reference_density;
};
