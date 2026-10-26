// SPDX-License-Identifier: Apache-2.0
#include "FourPhaseRow1D.h"
#include "Function.h"
registerMooseObject("FourPhaseFractureApp", FourPhaseRow1D);
InputParameters FourPhaseRow1D::validParams(){
 auto p=ADKernel::validParams();
 p.addRequiredRangeCheckedParam<unsigned int>("row","row < 18","0:u,1:vs,2:vg,3:vw,4..7:m,8..11:phi,12:pE,13:pg,14:pw,15:tau,16:d,17:rate");
 for(const auto & n:{"u","vs","vg","vw","m_A","m_B","m_g","m_w","phi_A","phi_B","phi_g","phi_w","pE","pg","pw","tau","d","rate"})
   p.addRequiredCoupledVar(n,"Coupled common-reference field");
 p.addParam<std::vector<Real>>("nu",{-1.,.8,.1,.1},"Mass-stoichiometric source coefficients, sum zero");
 p.addParam<std::vector<Real>>("drag",{1.,1.},"Positive gas/water drag resistance per current volume");
 p.addRangeCheckedParam<Real>("kinetic",.05,"kinetic >= 0","Reaction mobility");
 p.addRangeCheckedParam<Real>("beta",.1,"beta > 0","Referential damage viscosity");
 p.addParam<Real>("gravity",0.,"Body acceleration in X direction");
 p.addParam<FunctionName>("forcing","Optional exact manufactured strong-row load per reference volume");
 return p;
}
FourPhaseRow1D::FourPhaseRow1D(const InputParameters & p):ADKernel(p),_row(getParam<unsigned int>("row")),
_udot(adCoupledDot("u")),_ddot(adCoupledDot("d")),_taudot(adCoupledDot("tau")),
_rate(adCoupledValue("rate")),_pg(adCoupledValue("pg")),_pw(adCoupledValue("pw")),
_gpg(adCoupledGradient("pg")),_gpw(adCoupledGradient("pw")),_gtau(adCoupledGradient("tau")),
_F(getADMaterialProperty<Real>("F11")),_P(getADMaterialProperty<Real>("P11")),
_Y(getADMaterialProperty<Real>("damage_force")),_Xi(getADMaterialProperty<Real>("microstress")),
_nu(getParam<std::vector<Real>>("nu")),_drag(getParam<std::vector<Real>>("drag")),
_kinetic(getParam<Real>("kinetic")),_beta(getParam<Real>("beta")),_gravity(getParam<Real>("gravity")),
_forcing(isParamValid("forcing")?&getFunction("forcing"):nullptr)
{
 if(_nu.size()!=4 || _drag.size()!=2 || _drag[0]<=0 || _drag[1]<=0) mooseError("Invalid stoichiometry/drag");
 Real sum=0;for(auto x:_nu)sum+=x;if(std::abs(sum)>1e-12)mooseError("Mass stoichiometry must sum to zero");
 std::array<std::string,4> ns={"A","B","g","w"};
 for(unsigned i=0;i<4;++i){
  _m[i]=&adCoupledValue("m_"+ns[i]);_mdot[i]=&adCoupledDot("m_"+ns[i]);_phi[i]=&adCoupledValue("phi_"+ns[i]);
  _mu[i]=&getADMaterialProperty<Real>("mu_"+ns[i]);_pressure[i]=&getADMaterialProperty<Real>("pressure_"+ns[i]);
  _fraction[i]=&getADMaterialProperty<Real>("fraction_"+ns[i]);
 }
 std::array<std::string,3> vs={"vs","vg","vw"};
 for(unsigned i=0;i<3;++i){_v[i]=&adCoupledValue(vs[i]);_vdot[i]=&adCoupledDot(vs[i]);_gv[i]=&adCoupledGradient(vs[i]);}
}
ADReal FourPhaseRow1D::computeQpResidual(){
 const ADReal F=_F[_qp],vs=(*_v[0])[_qp];
 ADReal R=0,Q=0;
 if(_row==0) R=_udot[_qp]-vs;
 else if(_row==1){
   for(unsigned i=0;i<4;++i){
    const unsigned j=i<2?0:i-1;
    const ADReal v=(*_v[j])[_qp],a=(*_vdot[j])[_qp]+(v-vs)*(*_gv[j])[_qp](0)/F;
    R+=(*_m[i])[_qp]*(a-_gravity)+F*_nu[i]*_rate[_qp]*v;
   }
   Q=_P[_qp];
 }
 else if(_row==2 || _row==3){
   const unsigned i=_row,j=i-1;
   const ADReal v=(*_v[j])[_qp],rel=v-vs;
   const ADReal a=(*_vdot[j])[_qp]+rel*(*_gv[j])[_qp](0)/F;
   const ADReal gp=i==2?_gpg[_qp](0):_gpw[_qp](0);
   R=(*_m[i])[_qp]*(a-_gravity)+(*_phi[i])[_qp]*gp+F*_drag[i-2]*rel
       -F*_nu[i]*_rate[_qp]*(_gtau[_qp](0)/F-v);
 }
 else if(_row>=4 && _row<=7){
   const unsigned i=_row-4;R=(*_mdot[i])[_qp]-F*_nu[i]*_rate[_qp];
   if(i>=2)Q=-(*_m[i])[_qp]/F*((*_v[i-1])[_qp]-vs);
 }
 else if(_row>=8 && _row<=11) R=F*(*_fraction[_row-8])[_qp];
 else if(_row==12){R=-1;for(unsigned i=0;i<4;++i)R+=(*_phi[i])[_qp];}
 else if(_row==13)R=_pg[_qp]-(*_pressure[2])[_qp];
 else if(_row==14)R=_pw[_qp]-(*_pressure[3])[_qp];
 else if(_row==15)R=_taudot[_qp]-.5*vs*vs;
 else if(_row==16){R=_Y[_qp]+_beta*_ddot[_qp];Q=_Xi[_qp];}
 else if(_row==17){
   ADReal affinity=0;
   for(unsigned i=0;i<4;++i){
     ADReal delta=0;
     if(i>=2){const ADReal rel=(*_v[i-1])[_qp]-vs;delta=rel*(_gtau[_qp](0)/F-vs)-.5*rel*rel;}
     affinity+=_nu[i]*((*_mu[i])[_qp]+delta);
   }
   R=_rate[_qp]+_kinetic*affinity;
 }
 if(_forcing)R-=_forcing->value(_t,_q_point[_qp]);
 return _test[_i][_qp]*R+_grad_test[_i][_qp](0)*Q;
}
