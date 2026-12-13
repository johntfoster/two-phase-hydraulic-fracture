// SPDX-License-Identifier: Apache-2.0
#include "ADEGPhaseReservoirMassFlux.h"
#include "ReferenceEGReservoirFlux.h"
#include "Function.h"
registerMooseObject("FourPhaseFractureApp", ADEGPhaseReservoirMassFlux);
InputParameters ADEGPhaseReservoirMassFlux::validParams()
{
 auto p=ADIntegratedBC::validParams();
 p.addClassDescription("Parent EG pressure-reservoir phase mass flux, shared by all mass rows containing that phase.");
 for(auto name:{"negative_mass_flux","pressure","mobility"})p.addRequiredParam<MaterialPropertyName>(name,"Physical reference property.");
 p.addParam<FunctionName>("reservoir_pressure",0,"Prescribed intrinsic phase pressure.");
 p.addRangeCheckedParam<Real>("penalty",4,"penalty > 0","Pressure boundary penalty.");
 return p;
}
ADEGPhaseReservoirMassFlux::ADEGPhaseReservoirMassFlux(const InputParameters & p):ADIntegratedBC(p),
 _negative_flux(getADMaterialProperty<RealVectorValue>("negative_mass_flux")),
 _pressure(getADMaterialProperty<Real>("pressure")),_mobility(getADMaterialProperty<RankTwoTensor>("mobility")),
 _reservoir(getFunction("reservoir_pressure")),_penalty(getParam<Real>("penalty"))
{
 if(getParam<bool>("use_displaced_mesh"))paramError("use_displaced_mesh","The flux is already pulled back to the reference surface.");
}
ADReal ADEGPhaseReservoirMassFlux::computeQpResidual()
{
 return _test[_i][_qp]*ReferenceEG::reservoirFlux(_negative_flux[_qp],_pressure[_qp],_mobility[_qp],
   _normals[_qp],_current_elem->hmin(),_penalty,_reservoir.value(_t,_q_point[_qp]));
}
