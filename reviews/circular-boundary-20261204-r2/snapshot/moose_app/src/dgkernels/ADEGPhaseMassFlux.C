// SPDX-License-Identifier: Apache-2.0
// Adapted from the pinned parent EGSharedLiquidFluxDG; mass form only.
#include "ADEGPhaseMassFlux.h"
#include <algorithm>
registerMooseObject("FourPhaseFractureApp", ADEGPhaseMassFlux);
InputParameters ADEGPhaseMassFlux::validParams()
{
 auto p=ADDGKernel::validParams();
 p.addClassDescription("Centered shared physical phase mass flux with the parent EG pressure penalty.");
 p.addRequiredParam<MaterialPropertyName>("negative_mass_flux","Negative physical reference mass flux.");
 p.addRequiredParam<MaterialPropertyName>("pressure","Total intrinsic phase pressure.");
 p.addRequiredParam<MaterialPropertyName>("mobility","Reference pressure-penalty mass mobility.");
 p.addRangeCheckedParam<Real>("penalty",4,"penalty > 0","Pressure penalty multiplier.");
 return p;
}
ADEGPhaseMassFlux::ADEGPhaseMassFlux(const InputParameters & p):ADDGKernel(p),
 _negative_flux(getADMaterialProperty<RealVectorValue>("negative_mass_flux")),
 _neighbor_flux(getNeighborADMaterialProperty<RealVectorValue>(getParam<MaterialPropertyName>("negative_mass_flux"))),
 _pressure(getADMaterialProperty<Real>("pressure")),
 _neighbor_pressure(getNeighborADMaterialProperty<Real>(getParam<MaterialPropertyName>("pressure"))),
 _mobility(getADMaterialProperty<RankTwoTensor>("mobility")),
 _neighbor_mobility(getNeighborADMaterialProperty<RankTwoTensor>(getParam<MaterialPropertyName>("mobility"))),
 _penalty(getParam<Real>("penalty"))
{
 if(_var.feType().family!=MONOMIAL || _var.feType().order!=CONSTANT)
  paramError("variable","Use the constant enrichment test; continuous face-flux tests cancel.");
}
ADReal ADEGPhaseMassFlux::computeQpResidual(Moose::DGResidualType type)
{
 const auto & n=_normals[_qp];
 const Real h=std::min(_current_elem->hmin(),_neighbor_elem->hmin());
 const ADReal mobility=.5*(n*(_mobility[_qp]*n)+n*(_neighbor_mobility[_qp]*n));
 const ADReal flux=-.5*((_negative_flux[_qp]+_neighbor_flux[_qp])*n)
       +_penalty/h*mobility*(_pressure[_qp]-_neighbor_pressure[_qp]);
 return type==Moose::Element ? flux*_test[_i][_qp] : -flux*_test_neighbor[_i][_qp];
}
