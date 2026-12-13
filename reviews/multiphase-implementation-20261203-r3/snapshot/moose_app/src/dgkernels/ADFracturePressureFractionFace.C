// SPDX-License-Identifier: Apache-2.0
#include "ADFracturePressureFractionFace.h"
registerMooseObject("FourPhaseFractureApp", ADFracturePressureFractionFace);

InputParameters ADFracturePressureFractionFace::validParams()
{
  auto p=ADDGKernel::validParams();
  p.addClassDescription("Reversible pressure-fraction interface work for continuous intrinsic fluid velocity.");
  p.addRequiredRangeCheckedParam<unsigned>("component","component < 3","Velocity component.");
  p.addRequiredParam<MaterialPropertyName>("pressure","Intrinsic fluid pressure property.");
  p.addRequiredParam<MaterialPropertyName>("fraction","Current fluid fraction property.");
  return p;
}
ADFracturePressureFractionFace::ADFracturePressureFractionFace(const InputParameters & p)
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
}
ADReal ADFracturePressureFractionFace::computeQpResidual(Moose::DGResidualType type)
{
  const auto cofactor=(_Finv[_qp].transpose()*_J[_qp]+
                        _neighbor_Finv[_qp].transpose()*_neighbor_J[_qp])*.5;
  const auto normal=cofactor*_normals[_qp];
  const ADReal force=-.5*(_pressure[_qp]+_neighbor_pressure[_qp])*
                       (_neighbor_fraction[_qp]-_fraction[_qp])*normal(_component);
  // The velocity trace is continuous: the two half contributions add on
  // shared global DOFs. This is an average of tests, not a test jump.
  return .5*force*(type==Moose::Element ? _test[_i][_qp] : _test_neighbor[_i][_qp]);
}
