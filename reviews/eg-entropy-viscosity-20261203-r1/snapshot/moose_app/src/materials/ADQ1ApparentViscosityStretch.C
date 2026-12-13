// SPDX-License-Identifier: Apache-2.0
#include "ADQ1ApparentViscosityStretch.h"

#include "libmesh/elem.h"

registerMooseObject("FourPhaseFractureApp", ADQ1ApparentViscosityStretch);

namespace
{
template <typename T>
T
mappingDeterminant(const std::array<std::array<T, 2>, 4> & nodes, Real xi, Real eta)
{
  const std::array<Real, 4> derivative_xi = {eta - 1, 1 - eta, eta + 1, -eta - 1};
  const std::array<Real, 4> derivative_eta = {xi - 1, -xi - 1, xi + 1, 1 - xi};
  std::array<T, 2> dx_dxi{0, 0}, dx_deta{0, 0};
  for (unsigned int node = 0; node < 4; ++node)
    for (unsigned int component = 0; component < 2; ++component)
    {
      dx_dxi[component] += nodes[node][component] * (derivative_xi[node] / 4);
      dx_deta[component] += nodes[node][component] * (derivative_eta[node] / 4);
    }
  return dx_dxi[0] * dx_deta[1] - dx_dxi[1] * dx_deta[0];
}
}

InputParameters
ADQ1ApparentViscosityStretch::validParams()
{
  auto params = Material::validParams();
  params.addClassDescription("Computes the Wilson–Landis Appendix B Q1 element stretch for "
                             "apparent fluid viscosity.");
  params.addRequiredCoupledVar("displacement_x", "First-order horizontal displacement.");
  params.addRequiredCoupledVar("displacement_y", "First-order vertical displacement.");
  params.set<MooseEnum>("constant_on") = "ELEMENT";
  return params;
}

ADQ1ApparentViscosityStretch::ADQ1ApparentViscosityStretch(const InputParameters & parameters)
  : Material(parameters),
    _displacement_dofs{&adCoupledDofValues("displacement_x"),
                       &adCoupledDofValues("displacement_y")},
    _effective_jacobian(declareADProperty<Real>("fracture_apparent_viscosity_stretch"))
{
}

void
ADQ1ApparentViscosityStretch::computeQpProperties()
{
  const auto element = _current_elem;
  if (element->dim() != 2 || element->n_vertices() != 4 || _displacement_dofs[0]->size() != 4 ||
      _displacement_dofs[1]->size() != 4)
    mooseError("The apparent-viscosity stretch requires quadrilaterals and Q1 displacements.");

  std::array<std::array<Real, 2>, 4> reference;
  std::array<std::array<ADReal, 2>, 4> current;
  for (unsigned int node = 0; node < 4; ++node)
    for (unsigned int component = 0; component < 2; ++component)
    {
      reference[node][component] = element->point(node)(component);
      current[node][component] = reference[node][component] + (*_displacement_dofs[component])[node];
    }

  // The determinant of a bilinear map is affine, so its mean is its center value.
  const ADReal average = mappingDeterminant(current, 0, 0) / mappingDeterminant(reference, 0, 0);
  ADReal maximum = 0;
  for (const Real xi : {-1, 1})
    for (const Real eta : {-1, 1})
    {
      const Real reference_det = mappingDeterminant(reference, xi, eta);
      const ADReal current_det = mappingDeterminant(current, xi, eta);
      if (!(reference_det > 0) || !(current_det > 0))
        mooseException("The Q1 apparent viscosity requires positive corner Jacobians.");
      const ADReal jacobian = current_det / reference_det;
      if (jacobian > maximum)
        maximum = jacobian;
    }

  _effective_jacobian[_qp] = 0.7 * average + 0.3 * maximum;
}
