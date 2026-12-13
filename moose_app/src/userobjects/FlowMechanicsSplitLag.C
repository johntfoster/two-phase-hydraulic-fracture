// SPDX-License-Identifier: Apache-2.0
#include "FlowMechanicsSplitLag.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/numeric_vector.h"

registerMooseObject("FourPhaseFractureApp", FlowMechanicsSplitLag);

InputParameters
FlowMechanicsSplitLag::validParams()
{
  auto p = GeneralUserObject::validParams();
  p.addRequiredParam<NonlinearSystemName>("flow_system", "Flow nonlinear system");
  p.addParam<TagName>("tag", "split_previous", "Previous outer-iterate solution tag");
  p.set<ExecFlagEnum>("execute_on") = "INITIAL TIMESTEP_BEGIN";
  p.addClassDescription("Initializes the numerical flow/mechanics split iterate without advancing time.");
  return p;
}

FlowMechanicsSplitLag::FlowMechanicsSplitLag(const InputParameters & p) : GeneralUserObject(p) {}

void
FlowMechanicsSplitLag::execute()
{
  auto & sys = _fe_problem.getNonlinearSystemBase(
      _fe_problem.solverSysNum(getParam<NonlinearSystemName>("flow_system")));
  auto & lag = sys.getVector(_fe_problem.getVectorTagID(getParam<TagName>("tag")));
  lag = *sys.currentSolution();
  lag.close();
}
