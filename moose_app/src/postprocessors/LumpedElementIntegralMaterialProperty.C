// SPDX-License-Identifier: Apache-2.0
#include "LumpedElementIntegralMaterialProperty.h"

registerMooseObject("FourPhaseFractureApp", LumpedElementIntegralMaterialProperty);

InputParameters
LumpedElementIntegralMaterialProperty::validParams()
{
  auto params = ElementIntegralPostprocessor::validParams();
  params.addClassDescription("Integral of a material property with the nodal (lumped) rule "
                             "of a nodal variable; the quadrature must contain the nodes.");
  params.addRequiredParam<MaterialPropertyName>("mat_prop", "Property to integrate.");
  params.addRequiredCoupledVar("lumping_variable", "Nodal variable whose shape functions give the rule.");
  return params;
}

LumpedElementIntegralMaterialProperty::LumpedElementIntegralMaterialProperty(
    const InputParameters & parameters)
  : ElementIntegralPostprocessor(parameters),
    _prop(getADMaterialProperty<Real>("mat_prop")),
    _lump_variable(*getVar("lumping_variable", 0))
{
}

Real
LumpedElementIntegralMaterialProperty::computeIntegral()
{
  const auto & phi = _lump_variable.phi();
  const auto n_qp = _qrule->n_points(), n_phi = phi.size();
  Real sum = 0;
  for (unsigned int k = 0; k < n_phi; ++k)
  {
    Real integral = 0;
    unsigned int node_qp = n_qp;
    for (unsigned int qp = 0; qp < n_qp; ++qp)
    {
      integral += _JxW[qp] * _coord[qp] * phi[k][qp];
      if (std::abs(phi[k][qp] - 1) < 1e-10)
      {
        bool nodal = true;
        for (unsigned int j = 0; j < n_phi; ++j)
          if (j != k && std::abs(phi[j][qp]) > 1e-10)
            nodal = false;
        if (nodal)
          node_qp = qp;
      }
    }
    if (node_qp == n_qp)
      mooseError(name(), ": no quadrature point at node ", k, "; use a nodal rule such as GAUSS_LOBATTO.");
    sum += integral * MetaPhysicL::raw_value(_prop[node_qp]);
  }
  return sum;
}
