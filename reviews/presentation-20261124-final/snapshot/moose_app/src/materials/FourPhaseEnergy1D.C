// SPDX-License-Identifier: Apache-2.0
#include "FourPhaseEnergy1D.h"
registerMooseObject("FourPhaseFractureApp", FourPhaseEnergy1D);
InputParameters FourPhaseEnergy1D::validParams()
{
  auto p=ADMaterial::validParams();
  for (const auto & n : {"m_A","m_B","m_g","m_w","phi_A","phi_B","phi_g","phi_w","u","d","pE"})
    p.addRequiredCoupledVar(n,"Primitive common-reference field");
  p.addParam<unsigned int>("model",1,"1: phase-resolved; 2: common composition-dependent fracture");
  p.addParam<std::vector<Real>>("r0",{2.,3.,.8,1.2},"Intrinsic reference densities A,B,g,w");
  p.addParam<std::vector<Real>>("Kg",{10.,12.,4.,8.},"Intrinsic compressibility moduli");
  p.addParam<std::vector<Real>>("shear",{1.4,.9},"Solid shear parameters");
  p.addParam<std::vector<Real>>("bulk",{2.6,1.8},"Solid skeleton bulk parameters");
  p.addParam<Real>("cap0",.3,"Linear capillary energy coefficient");
  p.addParam<Real>("cap1",.8,"Quadratic capillary energy coefficient");
  return p;
}
FourPhaseEnergy1D::FourPhaseEnergy1D(const InputParameters & p):ADMaterial(p),
_d(adCoupledValue("d")),_pe(adCoupledValue("pE")),_gu(adCoupledGradient("u")),_gd(adCoupledGradient("d")),
_r0(getParam<std::vector<Real>>("r0")),_kg(getParam<std::vector<Real>>("Kg")),
_shear(getParam<std::vector<Real>>("shear")),_bulk(getParam<std::vector<Real>>("bulk")),
_model(getParam<unsigned int>("model")),_cap0(getParam<Real>("cap0")),_cap1(getParam<Real>("cap1")),
_F(declareADProperty<Real>("F11")),_E(declareADProperty<Real>("energy")),_P(declareADProperty<Real>("P11")),
_Y(declareADProperty<Real>("damage_force")),_Xi(declareADProperty<Real>("microstress")),
_zeta(declareADProperty<Real>("zeta"))
{
 if(_r0.size()!=4 || _kg.size()!=4 || _shear.size()!=2 || _bulk.size()!=2 || (_model!=1 && _model!=2))
   mooseError("FourPhaseEnergy1D: invalid parameter dimensions or model");
 for(unsigned i=0;i<4;++i) if(_r0[i]<=0 || _kg[i]<=0) mooseError("Positive intrinsic reference densities and moduli required");
 for(unsigned i=0;i<2;++i) if(_shear[i]<=0 || _bulk[i]<=0) mooseError("Positive solid shear and bulk parameters required");
 std::array<std::string,4> n={"A","B","g","w"};
 for(unsigned i=0;i<4;++i){
   _m[i]=&adCoupledValue("m_"+n[i]); _phi[i]=&adCoupledValue("phi_"+n[i]);
   _mu[i]=&declareADProperty<Real>("mu_"+n[i]);
   _pressure[i]=&declareADProperty<Real>("pressure_"+n[i]);
   _fraction[i]=&declareADProperty<Real>("fraction_"+n[i]);
 }
}
void FourPhaseEnergy1D::computeQpProperties()
{
 const ADReal F=1.+_gu[_qp](0),d=_d[_qp],z=_gd[_qp](0)/F;
 if(F<=0) mooseException("Nonpositive deformation Jacobian");
 for(unsigned i=0;i<4;++i)
   if((*_m[i])[_qp]<=0 || (*_phi[i])[_qp]<=0) mooseException("FourPhaseEnergy1D requires four active positive phases");
 const ADReal mS=(*_m[0])[_qp]+(*_m[1])[_qp],c=(*_m[1])[_qp]/mS;
 _F[_qp]=F; _zeta[_qp]=c; _E[_qp]=0;_P[_qp]=0;_Y[_qp]=0;_Xi[_qp]=0;
 ADReal dc=0;
 for(unsigned i=0;i<4;++i){
   const ADReal m=(*_m[i])[_qp],phi=(*_phi[i])[_qp],x=m/(F*phi*_r0[i]);
   const ADReal p=_kg[i]*(x-1.);
   _E[_qp]+=m*_kg[i]/_r0[i]*(log(x)+1./x-1.);
   _P[_qp]-=phi*p;
   (*_mu[i])[_qp]=_kg[i]/_r0[i]*log(x);
   (*_pressure[i])[_qp]=p;
   (*_fraction[i])[_qp]=_pe[_qp]-p;
   if(i<2){
     const ADReal kap=_model==1?ADReal(i==0?.015:.025):.02+.01*c;
     const ADReal kapc=_model==1?ADReal(0):ADReal(.01);
     const ADReal G=_model==1?ADReal(i==0?.7:1.1):.7+.4*c+.15*c*(1.-c);
     const ADReal Gc=_model==1?ADReal(0):.55-.3*c;
     const ADReal ell=_model==1?ADReal(i==0?.18:.27):.18+.09*c;
     const ADReal ellc=_model==1?ADReal(0):ADReal(.09);
     const ADReal g=kap+(1.-kap)*(1.-d)*(1.-d),gd=-2.*(1.-kap)*(1.-d);
     const ADReal gc=kapc*(1.-(1.-d)*(1.-d));
     const ADReal I=F*F+2.,a=pow(F,-2./3.);
     const ADReal W=.5*_shear[i]*(a*I-3.)+.5*_bulk[i]*log(F)*log(F);
     const ADReal WF=.5*_shear[i]*a*(2.*F-2.*I/(3.*F))+_bulk[i]*log(F)/F;
     const ADReal Gamma=d*d/(2.*ell)+ell*z*z/2.;
     const ADReal h=G*Gamma,hd=G*d/ell,hz=G*ell*z;
     const ADReal hc=Gc*Gamma+G*ellc*(-d*d/(2.*ell*ell)+z*z/2.);
     _E[_qp]+=m*g*W/_r0[i]+F*phi*h;
     _P[_qp]+=m*g*WF/_r0[i]+phi*(h-z*hz);
     _Y[_qp]+=m*gd*W/_r0[i]+F*phi*hd;
     _Xi[_qp]+=phi*hz;
     (*_mu[i])[_qp]+=g*W/_r0[i];
     (*_fraction[i])[_qp]+=h;
     dc+=m*gc*W/_r0[i]+F*phi*hc;
   }
 }
 (*_mu[0])[_qp]-=dc*c/mS; (*_mu[1])[_qp]+=dc*(1.-c)/mS;
 const ADReal a=(*_phi[2])[_qp],b=(*_phi[3])[_qp],phi=a+b;
 const ADReal qc=_cap0*phi+_cap1*a*b/phi;
 _E[_qp]+=F*qc; _P[_qp]+=qc;
 (*_fraction[2])[_qp]+=_cap0+_cap1*b*b/(phi*phi);
 (*_fraction[3])[_qp]+=_cap0+_cap1*a*a/(phi*phi);
}
