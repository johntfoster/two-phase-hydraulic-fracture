// SPDX-License-Identifier: Apache-2.0
#include "ADFracturePressureJumpFace.h"

registerMooseObject("FourPhaseFractureApp", ADFracturePressureJumpFace);

InputParameters ADFracturePressureJumpFace::validParams()
{
  auto p = ADDGKernel::validParams();
  p.addClassDescription("Centered pressure-jump momentum work for continuous intrinsic velocity.");
  p.addRequiredRangeCheckedParam<unsigned>("component", "component < 3", "Velocity component.");
  p.addRequiredParam<MaterialPropertyName>("pressure", "Phase pressure used only for its jump; use the exact P0 phase-pressure enrichment when available.");
  p.addRequiredParam<MaterialPropertyName>("fraction", "Current phase-fraction property.");
  return p;
}

ADFracturePressureJumpFace::ADFracturePressureJumpFace(const InputParameters & p)
  : ADDGKernel(p), _component(getParam<unsigned>("component")),
    _pressure(getADMaterialProperty<Real>("pressure")),
    _neighbor_pressure(getNeighborADMaterialProperty<Real>(getParam<MaterialPropertyName>("pressure"))),
    _fraction(getADMaterialProperty<Real>("fraction")),
    _neighbor_fraction(getNeighborADMaterialProperty<Real>(getParam<MaterialPropertyName>("fraction"))),
    _J(getADMaterialProperty<Real>("fracture_J")),
    _neighbor_J(getNeighborADMaterialProperty<Real>("fracture_J")),
    _Finv(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse")),
    _neighbor_Finv(getNeighborADMaterialProperty<RankTwoTensor>("fracture_F_inverse"))
{
  if (getParam<bool>("use_displaced_mesh"))
    paramError("use_displaced_mesh", "The face work already includes its surface pull-back.");
}

ADReal ADFracturePressureJumpFace::computeQpResidual(Moose::DGResidualType type)
{
  const auto cofactor = (_Finv[_qp].transpose()*_J[_qp] +
                         _neighbor_Finv[_qp].transpose()*_neighbor_J[_qp]) * .5;
  const auto normal = cofactor * _normals[_qp];
  const ADReal force = -.5*(_fraction[_qp]+_neighbor_fraction[_qp]) *
                       (_pressure[_qp]-_neighbor_pressure[_qp]) * normal(_component);
  // The continuous test has two half contributions on shared global DOFs.
  return .5*force*(type == Moose::Element ? _test[_i][_qp] : _test_neighbor[_i][_qp]);
}
