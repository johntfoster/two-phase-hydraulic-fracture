// SPDX-License-Identifier: Apache-2.0
#include "ReferenceEGReservoirOutflow.h"
#include "ReferenceEGReservoirFlux.h"
#include "Function.h"
#include "metaphysicl/raw_type.h"
registerMooseObject("FourPhaseFractureApp", ReferenceEGReservoirOutflow);
InputParameters ReferenceEGReservoirOutflow::validParams()
{
 auto p=SideIntegralPostprocessor::validParams();
 p.addClassDescription("Integrated phase reservoir mass flux including the EG pressure penalty.");
 for(auto name:{"negative_mass_flux","pressure","mobility"})p.addRequiredParam<MaterialPropertyName>(name,"Physical reference property.");
 p.addParam<FunctionName>("reservoir_pressure",0,"Prescribed intrinsic phase pressure.");
 p.addRangeCheckedParam<Real>("penalty",4,"penalty > 0","Pressure boundary penalty.");
 return p;
}
ReferenceEGReservoirOutflow::ReferenceEGReservoirOutflow(const InputParameters & p):SideIntegralPostprocessor(p),
 _negative_flux(getADMaterialProperty<RealVectorValue>("negative_mass_flux")),
 _pressure(getADMaterialProperty<Real>("pressure")),_mobility(getADMaterialProperty<RankTwoTensor>("mobility")),
 _reservoir(getFunction("reservoir_pressure")),_penalty(getParam<Real>("penalty")){}
Real ReferenceEGReservoirOutflow::computeQpIntegral()
{
 return MetaPhysicL::raw_value(ReferenceEG::reservoirFlux(_negative_flux[_qp],_pressure[_qp],_mobility[_qp],
   _normals[_qp],_current_elem->hmin(),_penalty,_reservoir.value(_t,_q_point[_qp])));
}
