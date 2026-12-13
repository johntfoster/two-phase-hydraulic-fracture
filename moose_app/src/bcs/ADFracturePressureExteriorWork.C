// SPDX-License-Identifier: Apache-2.0
#include "ADFracturePressureExteriorWork.h"

registerMooseObject("FourPhaseFractureApp", ADFracturePressureExteriorWork);

InputParameters ADFracturePressureExteriorWork::validParams()
{
  auto p = ADIntegratedBC::validParams();
  p.addClassDescription("Exterior partial-pressure work in the reference pressure-gradient formulation; retain existing applied tractions.");
  p.addRequiredRangeCheckedParam<unsigned>("component", "component < 3", "Velocity component.");
  p.addRequiredParam<MaterialPropertyName>("pressure", "Full intrinsic phase-pressure property.");
  p.addRequiredParam<MaterialPropertyName>("fraction", "Current phase-fraction property.");
  return p;
}

ADFracturePressureExteriorWork::ADFracturePressureExteriorWork(const InputParameters & p)
  : ADIntegratedBC(p), _component(getParam<unsigned>("component")),
    _pressure(getADMaterialProperty<Real>("pressure")),
    _fraction(getADMaterialProperty<Real>("fraction")),
    _J(getADMaterialProperty<Real>("fracture_J")),
    _Finv(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse"))
{
  if (getParam<bool>("use_displaced_mesh"))
    paramError("use_displaced_mesh", "The exterior work already includes its surface pull-back.");
}

ADReal ADFracturePressureExteriorWork::computeQpResidual()
{
  const auto normal = (_Finv[_qp].transpose()*_normals[_qp])*_J[_qp];
  return -_test[_i][_qp]*_fraction[_qp]*_pressure[_qp]*normal(_component);
}
