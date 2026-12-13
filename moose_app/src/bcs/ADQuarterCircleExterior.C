// SPDX-License-Identifier: Apache-2.0
#include "ADQuarterCircleExterior.h"
#include "QuarterCircleExteriorData.h"
#include "MooseVariableScalar.h"
#include "MooseMesh.h"
#include "Assembly.h"
#include "ADUtils.h"
#include "Function.h"
#include "libmesh/quadrature.h"

registerMooseObject("FourPhaseFractureApp", ADQuarterCircleExterior);

InputParameters
ADQuarterCircleExterior::validParams()
{
  auto p = ADIntegratedBC::validParams();
  p.addClassDescription("Conservative displacement/modal coupling on a reference quarter circle.");
  p.addRequiredParam<UserObjectName>("exterior", "Shared quarter-circle exterior data.");
  p.addRequiredRangeCheckedParam<unsigned int>("component", "component < 2", "Cartesian component.");
  p.addRequiredCoupledVar("amplitudes", "Scalar modal displacement vector, order 1+2*modes.");
  p.addCoupledVar("remote_pressure_scalar",
      "Optional one-component scalar load parameter replacing the exterior pressure function; "
      "retains its AD pressure column in eq:active-exterior-loaded-modal-row.");
  return p;
}

ADQuarterCircleExterior::ADQuarterCircleExterior(const InputParameters & p)
  : ADIntegratedBC(p), _exterior(getUserObject<QuarterCircleExteriorData>("exterior")),
    _component(getParam<unsigned int>("component")), _modal_var(getScalarVar("amplitudes", 0)),
    _amplitudes(adCoupledScalarValue("amplitudes")),
    _scalar_remote_pressure(isCoupledScalar("remote_pressure_scalar")
                               ? &adCoupledScalarValue("remote_pressure_scalar") : nullptr),
    _remote_pressure(getFunctionByName(_exterior.remotePressureName())),
    _remote_stress_xx(getFunctionByName(_exterior.remoteStressXXName())),
    _remote_stress_yy(getFunctionByName(_exterior.remoteStressYYName()))
{
  if (isParamSetByUser("remote_pressure_scalar") && !_scalar_remote_pressure)
    paramError("remote_pressure_scalar", "Couple a scalar variable, not a spatial field.");
  if (_scalar_remote_pressure &&
      (coupledScalarComponents("remote_pressure_scalar") != 1 ||
       static_cast<unsigned int>(getScalarVar("remote_pressure_scalar", 0)->order()) != 1))
    paramError("remote_pressure_scalar", "The pressure load must have exactly one scalar degree of freedom.");
  if (_use_displaced_mesh)
    paramError("use_displaced_mesh", "The exterior uses fixed reference geometry.");
  if (_mesh.dimension() != 2)
    mooseError("The quarter-circle exterior is a two-dimensional plane-strain boundary.");
  if (static_cast<unsigned int>(_modal_var->order()) != _exterior.size())
    paramError("amplitudes", "Scalar order must equal 1+2*modes.");
  if (_var.feType().order != SECOND || _var.feType().family != LAGRANGE)
    mooseError("The exterior displacement field must use quadratic Lagrange elements.");
}

Real
ADQuarterCircleExterior::coefficient(unsigned int mode) const
{
  Real result = 0;
  for (unsigned int h = 0; h < _exterior.size(); ++h)
    result += _exterior.basis(h, _component, _q_point[_qp]) * _exterior.stiffness(h, mode);
  return result * _exterior.circleWeight(_q_point[_qp], MetaPhysicL::raw_value(_normals[_qp]));
}

ADReal
ADQuarterCircleExterior::computeQpResidual()
{
  ADReal traction = 0;
  for (unsigned int h = 0; h < _exterior.size(); ++h)
    traction += coefficient(h) * _amplitudes[h];
  // eq:active-exterior-loaded-field-row: prescribed total nominal traction
  // uses the actual reference normal, without the polar moment weight.
  traction -= _exterior.farTraction(_component, MetaPhysicL::raw_value(_normals[_qp]),
      _remote_stress_xx.value(_t, _exterior.center()),
      _remote_stress_yy.value(_t, _exterior.center()));
  return _test[_i][_qp] * traction;
}

void
ADQuarterCircleExterior::modalResiduals()
{
  _modal_residuals.assign(_exterior.size(), ADReal(0));
  const Real pressure = _remote_pressure.value(_t, _exterior.center());
  const Real xx = _remote_stress_xx.value(_t, _exterior.center());
  const Real yy = _remote_stress_yy.value(_t, _exterior.center());
  for (_qp = 0; _qp < _qrule->n_points(); ++_qp)
  {
    ADReal far;
    if (_scalar_remote_pressure)
      far = _exterior.farDisplacement(_component, _q_point[_qp], 0, xx, yy) +
            _exterior.farDisplacement(_component, _q_point[_qp], 1, 0, 0) *
                (*_scalar_remote_pressure)[0];
    else
      far = _exterior.farDisplacement(_component, _q_point[_qp], pressure, xx, yy);
    for (unsigned int h = 0; h < _exterior.size(); ++h)
      _modal_residuals[h] += _JxW[_qp] * _coord[_qp] * coefficient(h) *
          (_u[_qp] - far);
  }
}

void
ADQuarterCircleExterior::computeResidual()
{
  ADIntegratedBC::computeResidual();
  modalResiduals();
  std::vector<Real> values(_modal_residuals.size());
  for (unsigned int h = 0; h < values.size(); ++h)
    values[h] = MetaPhysicL::raw_value(_modal_residuals[h]);
  addResiduals(_assembly, values, _modal_var->dofIndices(), _modal_var->scalingFactor());
}

void
ADQuarterCircleExterior::computeJacobian()
{
  ADIntegratedBC::computeJacobian();
  modalResiduals();
  addJacobian(_assembly, _modal_residuals, _modal_var->dofIndices(), _modal_var->scalingFactor());
}

void
ADQuarterCircleExterior::computeResidualAndJacobian()
{
  ADIntegratedBC::computeResidualAndJacobian();
  modalResiduals();
  addResidualsAndJacobian(_assembly, _modal_residuals, _modal_var->dofIndices(), _modal_var->scalingFactor());
}

void
ADQuarterCircleExterior::computeOffDiagJacobian(unsigned int jvar)
{
  if (jvar == _var.number())
    computeJacobian();
}
