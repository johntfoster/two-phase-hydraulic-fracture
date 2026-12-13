#include "EGReferencePhaseInventories.h"
#include <cmath>
registerMooseObject("ReactingMixturePenaltyApp", EGReferencePhaseInventories);
InputParameters EGReferencePhaseInventories::validParams()
{
 InputParameters p=ADMaterial::validParams();
 for(const auto & n:{"phi","S_f","S_f_enr","p_f","p_f_enr","rho_f_bar","u_x","u_y"}) p.addRequiredCoupledVar(n,"Primitive field of reference inventory.");
 p.addRequiredParam<Real>("p_d","Capillary entry pressure.");p.addRequiredParam<Real>("d","Brooks-Corey exponent.");p.addRequiredParam<Real>("S_r","Residual saturation.");p.addParam<Real>("S_nr",0,"Residual nonwetting saturation.");p.addParam<Real>("Se_eps",.01,"Effective saturation floor.");p.addRequiredParam<Real>("R_specific","Gas constant.");p.addRequiredParam<Real>("temperature","Temperature.");return p;
}
EGReferencePhaseInventories::EGReferencePhaseInventories(const InputParameters & p)
 :ADMaterial(p),_phi(adCoupledValue("phi")),_S(adCoupledValue("S_f")),_Se(adCoupledValue("S_f_enr")),_p(adCoupledValue("p_f")),_pe(adCoupledValue("p_f_enr")),_rho(adCoupledValue("rho_f_bar")),_ux(adCoupledGradient("u_x")),_uy(adCoupledGradient("u_y")),_pd(getParam<Real>("p_d")),_sr(getParam<Real>("S_r")),_snr(getParam<Real>("S_nr")),_d(getParam<Real>("d")),_eps(getParam<Real>("Se_eps")),_RT(getParam<Real>("R_specific")*getParam<Real>("temperature")),_liquid(declareADProperty<Real>("raw_liquid_reference_density")),_gas(declareADProperty<Real>("raw_gas_reference_density")) {}
void EGReferencePhaseInventories::computeQpProperties()
{
 const ADReal J=(1+_ux[_qp](0))*(1+_uy[_qp](1))-_ux[_qp](1)*_uy[_qp](0);
 const ADReal S=_S[_qp]+_Se[_qp];
 ADReal Sc=S;if(Sc<_sr)Sc=_sr;if(Sc>1)Sc=1;
 ADReal se=(Sc-_sr)/(1-_sr-_snr);if(se<_eps)se=_eps;if(se>1)se=1;
 const ADReal gas_density=(_p[_qp]+_pe[_qp]+_pd*pow(se,-1/_d))/_RT;
 _liquid[_qp]=J*_phi[_qp]*S*_rho[_qp];_gas[_qp]=J*_phi[_qp]*(1-S)*gas_density;
}
