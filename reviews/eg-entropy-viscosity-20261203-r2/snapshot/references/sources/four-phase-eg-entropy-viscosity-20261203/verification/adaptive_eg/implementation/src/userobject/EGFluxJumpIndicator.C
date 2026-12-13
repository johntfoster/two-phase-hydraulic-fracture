#include "EGFluxJumpIndicator.h"
#include "metaphysicl/raw_type.h"
#include <algorithm>
registerMooseObject("ReactingMixturePenaltyApp", EGFluxJumpIndicator);
InputParameters EGFluxJumpIndicator::validParams()
{
 auto p=InternalSideUserObject::validParams();
 for (auto name:{"phi","S_f","S_f_enr"})p.addRequiredCoupledVar(name,"Raw liquid-field component.");
 p.addClassDescription("Facet liquid flux and saturation jumps in saturation-rate units; entropy residual detector only, no residual/flux modification.");
 return p;
}
EGFluxJumpIndicator::EGFluxJumpIndicator(const InputParameters & p)
 :InternalSideUserObject(p),_W(getADMaterialProperty<RealVectorValue>("rel_mass_flux_ref")),_Wn(getNeighborADMaterialProperty<RealVectorValue>("rel_mass_flux_ref")),_rho(getADMaterialProperty<Real>("rho_f_bar")),_rhon(getNeighborADMaterialProperty<Real>("rho_f_bar")),_J(getADMaterialProperty<Real>("jacobian")),_Jn(getNeighborADMaterialProperty<Real>("jacobian")),_phi(coupledValue("phi")),_phin(coupledNeighborValue("phi")),_S(coupledValue("S_f")),_Sn(coupledNeighborValue("S_f")),_Se(coupledValue("S_f_enr")),_Sen(coupledNeighborValue("S_f_enr")),_a(getMaterialProperty<RealVectorValue>("saturation_wave_speed")),_an(getNeighborMaterialProperty<RealVectorValue>("saturation_wave_speed")) {}
void EGFluxJumpIndicator::execute()
{
 Real r=0;
 const Real h=std::min(_current_elem->hmin(),_neighbor_elem->hmin());
 for(unsigned int q=0;q<_qrule->n_points();++q)
 {
  const auto w=MetaPhysicL::raw_value(_W[q]-_Wn[q]);
  const Real storage=std::max(1e-30,std::min(MetaPhysicL::raw_value(_J[q]*_rho[q])*_phi[q],MetaPhysicL::raw_value(_Jn[q]*_rhon[q])*_phin[q]));
  const Real speed=std::max(std::abs(_a[q]*_normals[q]),std::abs(_an[q]*_normals[q]));
  const Real jump=std::abs(_S[q]+_Se[q]-_Sn[q]-_Sen[q]);
  r=std::max(r,(std::abs(w*_normals[q])/storage+speed*jump)/h);
 }
 _rates[_current_elem->id()]=std::max(_rates[_current_elem->id()],r);
 _rates[_neighbor_elem->id()]=std::max(_rates[_neighbor_elem->id()],r);
}
void EGFluxJumpIndicator::threadJoin(const UserObject & other)
{
 for(auto & [id,r]:dynamic_cast<const EGFluxJumpIndicator &>(other)._rates)_rates[id]=std::max(_rates[id],r);
}
void EGFluxJumpIndicator::finalize()
{
 std::vector<dof_id_type> ids;std::vector<Real> values;
 for(auto & [id,r]:_rates){ids.push_back(id);values.push_back(r);}
 _communicator.allgather(ids);_communicator.allgather(values);
 for(unsigned int i=0;i<ids.size();++i)_rates[ids[i]]=std::max(_rates[ids[i]],values[i]);
}
