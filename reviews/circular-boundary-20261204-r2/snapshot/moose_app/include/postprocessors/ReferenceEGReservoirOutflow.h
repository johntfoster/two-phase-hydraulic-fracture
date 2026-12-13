// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "SideIntegralPostprocessor.h"
#include "RankTwoTensor.h"
class ReferenceEGReservoirOutflow : public SideIntegralPostprocessor
{
public:
 static InputParameters validParams();
 ReferenceEGReservoirOutflow(const InputParameters &);
protected:
 Real computeQpIntegral() override;
 const ADMaterialProperty<RealVectorValue> & _negative_flux;
 const ADMaterialProperty<Real> & _pressure;
 const ADMaterialProperty<RankTwoTensor> & _mobility;
 const Function & _reservoir;
 const Real _penalty;
};
