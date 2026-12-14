// SPDX-License-Identifier: Apache-2.0
#include "ADFractureWeakBalance.h"
#include "FEProblemBase.h"

registerMooseObject("FourPhaseFractureApp", ADFractureWeakBalance);

InputParameters
ADFractureWeakBalance::validParams()
{
  auto params = ADKernel::validParams();
  params.addClassDescription("Assembles a scalar balance on the solid reference mesh.");
  params.addParam<MaterialPropertyName>("local", "Residual multiplying the test function.");
  params.addParam<MaterialPropertyName>("gradient", "Coefficient of the reference test gradient.");
  params.addCoupledVar("rate_variable", "Field whose time derivative enters this balance. "
                       "The default is the primary variable.");
  params.addRangeCheckedParam<Real>("rate_coefficient", 0, "rate_coefficient >= 0",
                                    "Constant multiplier of the variable time derivative.");
  params.addParam<MaterialPropertyName>("rate_weight", "Material multiplier of the rate; use J for current-volume damage viscosity.");
  params.addParam<bool>("lumped", false,
                        "Evaluate the local term only at the node of each test function, weighted "
                        "by the integral of that test function (mass lumping). The quadrature rule "
                        "must contain the nodes, for example GAUSS_LOBATTO.");
  params.addCoupledVar("lumping_variable",
                       "With lumped = true: take the nodes and the lumping weights from the shape "
                       "functions of this nodal variable instead of the test functions. Used for "
                       "the piecewise-constant enrichment rows, so that they lump the local term "
                       "with the same nodal rule as the continuous rows.");
  return params;
}

ADFractureWeakBalance::ADFractureWeakBalance(const InputParameters & parameters)
  : ADKernel(parameters),
    _local(isParamValid("local") ? &getADMaterialProperty<Real>("local") : nullptr),
    _gradient(isParamValid("gradient") ? &getADMaterialProperty<RealVectorValue>("gradient")
                                         : nullptr),
    _rate_coefficient(getParam<Real>("rate_coefficient")),
    _rate_weight(isParamValid("rate_weight") ? &getADMaterialProperty<Real>("rate_weight") : nullptr),
    _rate(_rate_coefficient && _fe_problem.isTransient()
              ? (isCoupled("rate_variable") ? &adCoupledDot("rate_variable") : &_var.adUDot())
              : nullptr),
    _lumped(getParam<bool>("lumped")),
    _lump_variable(isCoupled("lumping_variable") ? getVar("lumping_variable", 0) : nullptr)
{
  if (_lump_variable && !_lumped)
    paramError("lumping_variable", "A lumping variable requires lumped = true.");
  if (_lumped && !_local)
    paramError("lumped", "Lumping requires a local residual.");
  if (!_local && !_gradient && !_rate_coefficient)
    paramError("local", "Supply a local residual, a gradient coefficient, or a rate.");
  if (_rate_weight && !_rate_coefficient)
    paramError("rate_weight", "A rate weight requires a positive rate coefficient.");
  if (isCoupled("rate_variable") && !_rate_coefficient)
    paramError("rate_variable", "A coupled rate requires a positive rate coefficient.");
  if (_rate_coefficient && !_fe_problem.isTransient())
    paramError("rate_coefficient", "A positive rate coefficient requires a transient run.");
}

void
ADFractureWeakBalance::precalculateResidual()
{
  if (!_lumped)
    return;
  if (_lump_variable)
  {
    // Weight of each quadrature point: the integral of the shape function whose node it is.
    const auto & phi = _lump_variable->phi();
    const auto n_qp = _qrule->n_points(), n_phi = phi.size();
    _lump_qp_weight.assign(n_qp, 0);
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
        mooseError(name(), ": no quadrature point at node ", k,
                   " of the lumping variable; lumping needs a nodal rule such as GAUSS_LOBATTO.");
      _lump_qp_weight[node_qp] += integral / (_JxW[node_qp] * _coord[node_qp]);
    }
    return;
  }
  const auto n_test = _test.size(), n_qp = _qrule->n_points();
  _lump_qp.assign(n_test, n_qp);
  _lump_weight.assign(n_test, 0);
  for (unsigned int i = 0; i < n_test; ++i)
  {
    Real integral = 0;
    for (unsigned int qp = 0; qp < n_qp; ++qp)
    {
      integral += _JxW[qp] * _coord[qp] * _test[i][qp];
      if (std::abs(_test[i][qp] - 1) < 1e-10)
      {
        bool nodal = true;
        for (unsigned int j = 0; j < n_test; ++j)
          if (j != i && std::abs(_test[j][qp]) > 1e-10)
            nodal = false;
        if (nodal)
          _lump_qp[i] = qp;
      }
    }
    if (_lump_qp[i] == n_qp)
      mooseError(name(), ": no quadrature point at the node of test function ", i,
                 "; lumping needs a nodal rule such as GAUSS_LOBATTO.");
    _lump_weight[i] = integral / (_JxW[_lump_qp[i]] * _coord[_lump_qp[i]]);
  }
}

ADReal
ADFractureWeakBalance::computeQpResidual()
{
  ADReal residual = 0;
  if (_local)
  {
    if (!_lumped)
      residual += _test[_i][_qp] * (*_local)[_qp];
    else if (_lump_variable)
      residual += _test[_i][_qp] * _lump_qp_weight[_qp] * (*_local)[_qp];
    else if (_qp == _lump_qp[_i])
      residual += _lump_weight[_i] * (*_local)[_qp];
  }
  if (_gradient)
    residual += _grad_test[_i][_qp] * (*_gradient)[_qp];
  if (_rate)
    residual += _test[_i][_qp] * _rate_coefficient * (_rate_weight ? (*_rate_weight)[_qp] : ADReal(1)) * (*_rate)[_qp];
  return residual;
}
