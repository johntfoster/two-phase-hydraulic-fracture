// SPDX-License-Identifier: Apache-2.0
#include "AcceleratedFlowMechanicsSplitLag.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/numeric_vector.h"

registerMooseObject("FourPhaseFractureApp", AcceleratedFlowMechanicsSplitLag);

InputParameters
AcceleratedFlowMechanicsSplitLag::validParams()
{
  auto p = FlowMechanicsSplitLag::validParams();
  p.addClassDescription("Initializes both outer-iterate blocks without advancing physical history.");
  return p;
}

AcceleratedFlowMechanicsSplitLag::AcceleratedFlowMechanicsSplitLag(const InputParameters & p)
  : FlowMechanicsSplitLag(p)
{
}

void
AcceleratedFlowMechanicsSplitLag::execute()
{
  for (unsigned int i = 0; i < _fe_problem.numNonlinearSystems(); ++i)
  {
    auto & sys = _fe_problem.getNonlinearSystemBase(i);
    auto & lag = sys.getVector(_fe_problem.getVectorTagID(getParam<TagName>("tag")));
    lag = *sys.currentSolution();
    lag.close();
  }
}
