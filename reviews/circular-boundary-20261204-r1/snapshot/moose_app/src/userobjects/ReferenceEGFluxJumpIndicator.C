// SPDX-License-Identifier: Apache-2.0
// Pinned parent EGFluxJumpIndicator; reconstructed phase and porosity properties.
#include "ReferenceEGFluxJumpIndicator.h"
#include "metaphysicl/raw_type.h"
#include <algorithm>
registerMooseObject("FourPhaseFractureApp", ReferenceEGFluxJumpIndicator);
InputParameters ReferenceEGFluxJumpIndicator::validParams()
{
 auto p=InternalSideUserObject::validParams();
 p.addClassDescription("Complete physical phase-flux and raw saturation facet detector; no residual modification.");
 for(auto name:{"saturation","saturation_enrichment"})p.addRequiredCoupledVar(name,"Raw total saturation component.");
 for(auto name:{"negative_mass_flux","density","porosity","wave_speed"})p.addRequiredParam<MaterialPropertyName>(name,"Accepted-state physical property.");
 return p;
}
ReferenceEGFluxJumpIndicator::ReferenceEGFluxJumpIndicator(const InputParameters & p):InternalSideUserObject(p),
 _negative_flux(getADMaterialProperty<RealVectorValue>("negative_mass_flux")),
 _neighbor_flux(getNeighborADMaterialProperty<RealVectorValue>(getParam<MaterialPropertyName>("negative_mass_flux"))),
 _rho(getADMaterialProperty<Real>("density")),_neighbor_rho(getNeighborADMaterialProperty<Real>(getParam<MaterialPropertyName>("density"))),
 _J(getADMaterialProperty<Real>("fracture_J")),_neighbor_J(getNeighborADMaterialProperty<Real>("fracture_J")),
 _phi(getADMaterialProperty<Real>("porosity")),_neighbor_phi(getNeighborADMaterialProperty<Real>(getParam<MaterialPropertyName>("porosity"))),
 _S(coupledValue("saturation")),_neighbor_S(coupledNeighborValue("saturation")),
 _enrichment(coupledValue("saturation_enrichment")),_neighbor_enrichment(coupledNeighborValue("saturation_enrichment")),
 _speed(getMaterialProperty<RealVectorValue>("wave_speed")),
 _neighbor_speed(getNeighborMaterialProperty<RealVectorValue>(getParam<MaterialPropertyName>("wave_speed"))){}
void ReferenceEGFluxJumpIndicator::execute()
{
 Real result=0;const Real h=std::min(_current_elem->hmin(),_neighbor_elem->hmin());
 for(unsigned q=0;q<_qrule->n_points();++q)
 {
  const auto jump=MetaPhysicL::raw_value(_negative_flux[q]-_neighbor_flux[q]);
  const Real storage=std::max(1e-30,std::min(MetaPhysicL::raw_value(_J[q]*_phi[q]*_rho[q]),MetaPhysicL::raw_value(_neighbor_J[q]*_neighbor_phi[q]*_neighbor_rho[q])));
  const Real speed=std::max(std::abs(_speed[q]*_normals[q]),std::abs(_neighbor_speed[q]*_normals[q]));
  const Real saturation_jump=std::abs(_S[q]+_enrichment[q]-_neighbor_S[q]-_neighbor_enrichment[q]);
  result=std::max(result,(std::abs(jump*_normals[q])/storage+speed*saturation_jump)/h);
 }
 _rates[_current_elem->id()]=std::max(_rates[_current_elem->id()],result);
 _rates[_neighbor_elem->id()]=std::max(_rates[_neighbor_elem->id()],result);
}
void ReferenceEGFluxJumpIndicator::threadJoin(const UserObject & other)
{
 for(const auto & item:dynamic_cast<const ReferenceEGFluxJumpIndicator &>(other)._rates)
  _rates[item.first]=std::max(_rates[item.first],item.second);
}
void ReferenceEGFluxJumpIndicator::finalize()
{
 std::vector<dof_id_type> ids;std::vector<Real> values;
 for(const auto & item:_rates){ids.push_back(item.first);values.push_back(item.second);}
 _communicator.allgather(ids);_communicator.allgather(values);
 for(unsigned i=0;i<ids.size();++i)_rates[ids[i]]=std::max(_rates[ids[i]],values[i]);
}
