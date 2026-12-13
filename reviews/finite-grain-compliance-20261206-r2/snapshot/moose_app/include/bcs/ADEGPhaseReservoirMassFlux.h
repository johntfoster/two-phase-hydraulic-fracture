// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADIntegratedBC.h"
#include "RankTwoTensor.h"
class ADEGPhaseReservoirMassFlux : public ADIntegratedBC
{
public:
 static InputParameters validParams();
 ADEGPhaseReservoirMassFlux(const InputParameters &);
protected:
 ADReal computeQpResidual() override;
 const ADMaterialProperty<RealVectorValue> & _negative_flux;
 const ADMaterialProperty<Real> & _pressure;
 const ADMaterialProperty<RankTwoTensor> & _mobility;
 const Function & _reservoir;
 const Real _penalty;
};
