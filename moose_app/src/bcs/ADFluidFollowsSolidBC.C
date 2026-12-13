// SPDX-License-Identifier: Apache-2.0
#include "ADFluidFollowsSolidBC.h"
#include "FEProblemBase.h"
#include "MooseVariableFE.h"

registerMooseObject("FourPhaseFractureApp", ADFluidFollowsSolidBC);

InputParameters
ADFluidFollowsSolidBC::validParams()
{
  auto p = ADNodalBC::validParams();
  p.addRequiredCoupledVar("displacement", "Solid displacement matching this intrinsic fluid velocity component.");
  p.addClassDescription("Sets intrinsic fluid velocity to the discrete solid displacement rate on a no-slip material boundary.");
  return p;
}

ADFluidFollowsSolidBC::ADFluidFollowsSolidBC(const InputParameters & p)
  : ADNodalBC(p), _solid_velocity(adCoupledDot("displacement"))
{
  if (!_fe_problem.isTransient())
    paramError("displacement", "Use a transient time integrator for displacement-rate boundary data.");
  if (_var.feType() != getVar("displacement", 0)->feType())
    paramError("displacement", "Use the same nodal interpolation for fluid velocity and displacement.");
}

ADReal
ADFluidFollowsSolidBC::computeQpResidual()
{
  return _u - _solid_velocity[_qp];
}
