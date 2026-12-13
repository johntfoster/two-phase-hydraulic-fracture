// SPDX-License-Identifier: Apache-2.0
#include "ADFractureMixtureMomentum.h"
#include "FEProblemBase.h"
#include <set>

registerMooseObject("FourPhaseFractureApp", ADFractureMixtureMomentum);
InputParameters ADFractureMixtureMomentum::validParams()
{
  auto p = ADKernel::validParams();
  p.addClassDescription("Aggregate reference momentum for the active constituent energy and selected fluids.");
  p.addRequiredRangeCheckedParam<unsigned>("component", "component < 3", "Spatial component.");
  p.addParam<MaterialPropertyName>("solid_mass_A", "fracture_solid_mass_A", "Reference A mass.");
  p.addParam<MaterialPropertyName>("solid_mass_B", "fracture_solid_mass_B", "Reference B mass.");
  p.addCoupledVar("solid_velocity", "Solid velocity component if inertia is retained.");
  p.addParam<bool>("include_inertia", true, "Retain solid acceleration in a transient solve.");
  p.addParam<Real>("solid_body_acceleration", 0, "Body acceleration for this solid component.");
  p.addParam<std::vector<std::string>>("fluid_phases", {"g", "w"}, "Fixed active fluids: g, w, or an empty viscosity-free reduction.");
  return p;
}
ADFractureMixtureMomentum::ADFractureMixtureMomentum(const InputParameters & p)
  : ADKernel(p), _component(getParam<unsigned>("component")),
    _mass_A(getADMaterialProperty<Real>("solid_mass_A")),
    _mass_B(getADMaterialProperty<Real>("solid_mass_B")),
    _solid_acceleration(_fe_problem.isTransient() && getParam<bool>("include_inertia") && isCoupled("solid_velocity")
                            ? &adCoupledDot("solid_velocity") : nullptr),
    _solid_body_acceleration(getParam<Real>("solid_body_acceleration")),
    _solid_pressure_piola(getADMaterialProperty<RankTwoTensor>("fracture_solid_pressure_piola"))
{
  if (_fe_problem.isTransient() && getParam<bool>("include_inertia") && !isCoupled("solid_velocity"))
    paramError("solid_velocity", "Couple solid velocity when retaining its acceleration.");
  std::set<std::string> seen;
  for (const auto & phase : getParam<std::vector<std::string>>("fluid_phases"))
  {
    if ((phase!="g" && phase!="w") || !seen.insert(phase).second)
      paramError("fluid_phases", "Select each fixed active fluid at most once.");
    _viscous_piola.push_back(&getADMaterialProperty<RankTwoTensor>("fracture_viscous_piola_"+phase));
    _fluid_inertia_body.push_back(&getADMaterialProperty<RealVectorValue>("fracture_inertia_body_"+phase));
  }
}
ADReal ADFractureMixtureMomentum::computeQpResidual()
{
  ADReal acceleration=-_solid_body_acceleration;
  if (_solid_acceleration) acceleration+=(*_solid_acceleration)[_qp];
  ADReal local=(_mass_A[_qp]+_mass_B[_qp])*acceleration;
  for (const auto * body : _fluid_inertia_body) local+=(*body)[_qp](_component);
  ADReal result=_test[_i][_qp]*local;
  for (unsigned j=0;j<3;++j)
  {
    ADReal stress=_solid_pressure_piola[_qp](_component,j);
    for (const auto * phase : _viscous_piola) stress+=(*phase)[_qp](_component,j);
    result+=_grad_test[_i][_qp](j)*stress;
  }
  return result;
}
