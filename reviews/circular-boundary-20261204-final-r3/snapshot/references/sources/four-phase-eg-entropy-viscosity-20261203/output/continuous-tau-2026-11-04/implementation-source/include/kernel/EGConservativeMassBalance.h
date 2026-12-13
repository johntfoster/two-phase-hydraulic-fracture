#pragma once
#include "ADTimeKernel.h"

/** Backward-Euler reference phase-mass balance for compressible liquid, in undivided mass form. */
class EGConservativeMassBalance : public ADTimeKernel
{
public:
  static InputParameters validParams();
  EGConservativeMassBalance(const InputParameters & parameters);
  void initialSetup() override;
protected:
  ADReal computeQpResidual() override;
  const ADMaterialProperty<Real> & _liquid;
  const MaterialProperty<Real> & _liquid_old;
  const ADMaterialProperty<Real> & _gas;
  const MaterialProperty<Real> & _gas_old;
  const ADMaterialProperty<RealVectorValue> & _flux;
  const ADMaterialProperty<Real> & _J;
  const ADMaterialProperty<Real> & _source;
  const bool _overall;
};
