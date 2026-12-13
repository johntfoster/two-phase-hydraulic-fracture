#pragma once

#include "ADDGKernel.h"
#include "RankTwoTensor.h"

/** A single reference liquid MASS flux used in both EG phase-balance rows.
 * P0 tests only: no adjoint term is assembled here.
 */
class EGSharedLiquidFluxDG : public ADDGKernel
{
public:
  static InputParameters validParams();
  EGSharedLiquidFluxDG(const InputParameters & parameters);
protected:
  ADReal computeQpResidual(Moose::DGResidualType type) override;
  const ADMaterialProperty<RealVectorValue> & _W;
  const ADMaterialProperty<RealVectorValue> & _W_neighbor;
  const ADMaterialProperty<RankTwoTensor> & _M;
  const ADMaterialProperty<RankTwoTensor> & _M_neighbor;
  const ADVariableValue & _pressure_enrichment;
  const ADVariableValue & _pressure_enrichment_neighbor;
  const ADMaterialProperty<Real> & _rho;
  const ADMaterialProperty<Real> & _rho_neighbor;
  const Real _sigma;
  const bool _divide_by_density;
};
