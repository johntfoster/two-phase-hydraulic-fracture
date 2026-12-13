// SPDX-License-Identifier: Apache-2.0
// Parent SaturationEntropyDiffusion in phase-mass units.
#include "ADEGEntropyDiffusion.h"
registerMooseObject("FourPhaseFractureApp", ADEGEntropyDiffusion);
InputParameters ADEGEntropyDiffusion::validParams()
{
 auto p=ADKernel::validParams();
 p.addClassDescription("Density-weighted frozen entropy diffusion shared by total and selected-phase mass rows.");
 p.addRequiredCoupledVar("saturation","Continuous saturation component.");
 p.addRequiredCoupledVar("viscosity","Frozen elementwise constant entropy viscosity.");
 p.addRequiredParam<MaterialPropertyName>("density","Intrinsic density of the stabilized phase.");
 return p;
}
ADEGEntropyDiffusion::ADEGEntropyDiffusion(const InputParameters & p):ADKernel(p),
 _gradient(adCoupledGradient("saturation")),_viscosity(coupledValue("viscosity")),
 _density(getADMaterialProperty<Real>("density")){}
ADReal ADEGEntropyDiffusion::computeQpResidual()
{ return _density[_qp]*_viscosity[_qp]*(_gradient[_qp]*_grad_test[_i][_qp]); }
