// SPDX-License-Identifier: Apache-2.0
#include "ReferenceEGDarcyTransport.h"
#include "metaphysicl/raw_type.h"
registerMooseObject("FourPhaseFractureApp", ReferenceEGDarcyTransport);
InputParameters ReferenceEGDarcyTransport::validParams()
{
 auto p=Material::validParams();
 p.addClassDescription("Parent EG reference Darcy mobility and supplied constitutive saturation sensitivity, for the Darcy reduction.");
 for(auto name:{"density","porosity","relative_permeability","log_mobility_sensitivity","negative_volume_flux"})
  p.addRequiredParam<MaterialPropertyName>(name,"Physical constitutive property.");
 p.addRequiredParam<std::string>("prefix","Output property prefix.");
 p.addRangeCheckedParam<Real>("viscosity",1,"viscosity > 0","Physical phase viscosity.");
 p.addRangeCheckedParam<Real>("permeability",1,"permeability > 0","Physical matrix permeability.");
 return p;
}
ReferenceEGDarcyTransport::ReferenceEGDarcyTransport(const InputParameters & p):Material(p),
 _density(getADMaterialProperty<Real>("density")),_porosity(getADMaterialProperty<Real>("porosity")),
 _J(getADMaterialProperty<Real>("fracture_J")),_drag(getADMaterialProperty<Real>("fracture_drag_weight")),
 _kr(getADMaterialProperty<Real>("relative_permeability")),_log_sensitivity(getADMaterialProperty<Real>("log_mobility_sensitivity")),
 _negative_volume_flux(getADMaterialProperty<RealVectorValue>("negative_volume_flux")),
 _inverse(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse")),
 _viscosity(getParam<Real>("viscosity")),_permeability(getParam<Real>("permeability")),
 _mobility(declareADProperty<RankTwoTensor>(getParam<std::string>("prefix")+"_mobility")),
 _speed(declareProperty<RealVectorValue>(getParam<std::string>("prefix")+"_speed")){}
void ReferenceEGDarcyTransport::computeQpProperties()
{
 if(!(_drag[_qp]>0 && _porosity[_qp]>0))
  mooseException("The Darcy EG transport reduction requires positive matrix drag and porosity.");
 _mobility[_qp]=_inverse[_qp]*_inverse[_qp].transpose()*
     (_J[_qp]*_density[_qp]*_permeability*_kr[_qp]/(_viscosity*_drag[_qp]));
 _speed[_qp]=MetaPhysicL::raw_value(-_negative_volume_flux[_qp]*
       (_log_sensitivity[_qp]/(_J[_qp]*_porosity[_qp])));
}
