// SPDX-License-Identifier: Apache-2.0
// Parent entropy SIPG face form, including its continuous-test adjoint term.
#include "ADEGEntropyDiffusionFace.h"
#include <algorithm>
registerMooseObject("FourPhaseFractureApp", ADEGEntropyDiffusionFace);
InputParameters ADEGEntropyDiffusionFace::validParams()
{
 auto p=ADDGKernel::validParams();
 p.addClassDescription("Full EG entropy diffusion face form; assemble on both continuous and enrichment rows.");
 p.addRequiredCoupledVar("saturation","Continuous saturation.");
 p.addRequiredCoupledVar("saturation_enrichment","Constant saturation enrichment.");
 p.addRequiredCoupledVar("viscosity","Frozen element viscosity.");
 p.addRequiredParam<MaterialPropertyName>("density","Intrinsic phase density.");
 p.addRangeCheckedParam<Real>("penalty",4,"penalty > 0","Entropy diffusion penalty.");
 return p;
}
ADEGEntropyDiffusionFace::ADEGEntropyDiffusionFace(const InputParameters & p):ADDGKernel(p),
 _gradient(adCoupledGradient("saturation")),_neighbor_gradient(adCoupledNeighborGradient("saturation")),
 _increment(adCoupledValue("saturation_enrichment")),_neighbor_increment(adCoupledNeighborValue("saturation_enrichment")),
 _viscosity(coupledValue("viscosity")),_neighbor_viscosity(coupledNeighborValue("viscosity")),
 _density(getADMaterialProperty<Real>("density")),
 _neighbor_density(getNeighborADMaterialProperty<Real>(getParam<MaterialPropertyName>("density"))),
 _penalty(getParam<Real>("penalty")){}
ADReal ADEGEntropyDiffusionFace::computeQpResidual(Moose::DGResidualType type)
{
 const auto & n=_normals[_qp];
 const ADReal a=_density[_qp]*_viscosity[_qp], b=_neighbor_density[_qp]*_neighbor_viscosity[_qp];
 const ADReal jump=_increment[_qp]-_neighbor_increment[_qp];
 const Real h=std::min(_current_elem->hmin(),_neighbor_elem->hmin());
 const ADReal flux=-.5*((a*_gradient[_qp]+b*_neighbor_gradient[_qp])*n)
                    +_penalty/h*.5*(a+b)*jump;
 if(type==Moose::Element)
  return flux*_test[_i][_qp]-.5*a*(_grad_test[_i][_qp]*n)*jump;
 return -flux*_test_neighbor[_i][_qp]-.5*b*(_grad_test_neighbor[_i][_qp]*n)*jump;
}
