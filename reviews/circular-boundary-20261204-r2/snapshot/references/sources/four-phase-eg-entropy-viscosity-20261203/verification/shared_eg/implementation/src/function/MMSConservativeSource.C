#include "MMSConservativeSource.h"
#include <cmath>
#include <algorithm>
registerMooseObject("ReactingMixturePenaltyApp", MMSConservativeSource);
InputParameters MMSConservativeSource::validParams()
{
  InputParameters params = Function::validParams();
  params.addRequiredParam<bool>("overall", "Overall rather than liquid mass source.");
  params.addParam<bool>("discrete_storage", true, "Replace exact continuous inventory rate by exact BE difference for spatial MMS.");
  for (const auto & name : {"primitive_source", "phi_source", "rho_source", "phi", "S", "rho", "p", "uxx", "uxy", "uyx", "uyy"})
    params.addRequiredParam<FunctionName>(name, "Exact manufactured field, derivative, or primitive source.");
  params.addParam<Real>("p_d", 1e5, "Capillary entry pressure.");
  params.addParam<Real>("S_r", .15, "Residual saturation.");
  params.addParam<Real>("d", 2., "Brooks-Corey exponent.");
  params.addParam<Real>("RT", 4124.*473.15, "Specific gas constant times temperature.");
  return params;
}
MMSConservativeSource::MMSConservativeSource(const InputParameters & p)
 : Function(p), FunctionInterface(this), _overall(getParam<bool>("overall")),
   _discrete(getParam<bool>("discrete_storage")),
   _primitive(getFunction("primitive_source")), _phi_source(getFunction("phi_source")),
   _rho_source(getFunction("rho_source")), _phi(getFunction("phi")), _S(getFunction("S")),
   _rho(getFunction("rho")), _p(getFunction("p")), _uxx(getFunction("uxx")),
   _uxy(getFunction("uxy")), _uyx(getFunction("uyx")), _uyy(getFunction("uyy")),
   _pd(getParam<Real>("p_d")), _sr(getParam<Real>("S_r")), _d(getParam<Real>("d")), _RT(getParam<Real>("RT")) {}
Real MMSConservativeSource::inventory(Real t, const Point & p) const
{
 const Real F00=1+_uxx.value(t,p), F01=_uxy.value(t,p), F10=_uyx.value(t,p), F11=1+_uyy.value(t,p);
 const Real J=F00*F11-F01*F10, s=_S.value(t,p), phi=_phi.value(t,p), rho=_rho.value(t,p);
 const Real rg=(_p.value(t,p)+_pd*std::pow((s-_sr)/(1-_sr),-1/_d))/_RT;
 return J*phi*(s*rho+(_overall ? (1-s)*rg : 0));
}
Real MMSConservativeSource::inventoryRate(Real t, const Point & p) const
{
 const Real F00=1+_uxx.value(t,p), F01=_uxy.value(t,p), F10=_uyx.value(t,p), F11=1+_uyy.value(t,p);
 const Real J=F00*F11-F01*F10;
 const Real Jdot=_uxx.timeDerivative(t,p)*F11+F00*_uyy.timeDerivative(t,p)-_uxy.timeDerivative(t,p)*F10-F01*_uyx.timeDerivative(t,p);
 const Real s=_S.value(t,p), phi=_phi.value(t,p), rho=_rho.value(t,p), sd=_S.timeDerivative(t,p);
 const Real pc=_pd*std::pow((s-_sr)/(1-_sr),-1/_d);
 const Real rg=(_p.value(t,p)+pc)/_RT;
 const Real rgdot=(_p.timeDerivative(t,p)-pc*sd/(_d*(s-_sr)))/_RT;
 const Real mixture=s*rho+(_overall ? (1-s)*rg : 0);
 const Real rate=sd*rho+s*_rho.timeDerivative(t,p)+(_overall ? -sd*rg+(1-s)*rgdot : 0);
 return (Jdot*phi+J*_phi.timeDerivative(t,p))*mixture+J*phi*rate;
}
Real MMSConservativeSource::value(Real t, const Point & p) const
{
 const Real s=_S.value(t,p), phi=_phi.value(t,p), rho=_rho.value(t,p);
 const Real rg=(_p.value(t,p)+_pd*std::pow((s-_sr)/(1-_sr),-1/_d))/_RT;
 // Product rule: f_total^mass = f_p + phi*S*f_rho - rho_hat*f_phi;
 // f_liquid^mass = rho*f_S + phi*S*f_rho - rho*S*f_phi.
 Real f=(_overall ? 1 : rho)*_primitive.value(t,p)+phi*s*_rho_source.value(t,p)
       -(_overall ? s*rho+(1-s)*rg : s*rho)*_phi_source.value(t,p);
 if (_discrete && t>0)
 {
   const Real step=std::abs(t-_t_old)<=1e-12*std::max(1.,std::abs(t)) ? _dt_old : _dt;
   if(step>0) f+=(inventory(t,p)-inventory(t-step,p))/step-inventoryRate(t,p);
 }
 return f;
}
