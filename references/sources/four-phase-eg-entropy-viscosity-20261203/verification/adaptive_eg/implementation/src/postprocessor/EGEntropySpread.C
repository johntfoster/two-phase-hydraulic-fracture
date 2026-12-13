#include "EGEntropySpread.h"
#include <algorithm>
#include <cmath>
#include <limits>
registerMooseObject("ReactingMixturePenaltyApp", EGEntropySpread);
InputParameters EGEntropySpread::validParams()
{
 auto p=ElementPostprocessor::validParams();
 p.addRequiredCoupledVar("S_f","Continuous saturation.");p.addRequiredCoupledVar("S_f_enr","Raw enrichment.");
 p.addParam<Real>("eps_E",1e-4,"Entropy regularization.");p.addParam<Real>("norm_floor",1e-8,"Normalization floor.");
 p.addClassDescription("Entropy spread computed directly from current raw fields before the viscosity auxiliary; avoids stale entropy auxiliary values.");return p;
}
EGEntropySpread::EGEntropySpread(const InputParameters & p):ElementPostprocessor(p),_S(coupledValue("S_f")),_Se(coupledValue("S_f_enr")),_eps(getParam<Real>("eps_E")),_floor(getParam<Real>("norm_floor")) {}
void EGEntropySpread::initialize(){_min=std::numeric_limits<Real>::max();_max=-_min;}
void EGEntropySpread::execute()
{
 Real integral=0,volume=0;
 for(unsigned int q=0;q<_qrule->n_points();++q)
 {
  const Real s=std::clamp(_S[q]+_Se[q],0.0,1.0);const Real w=_JxW[q]*_coord[q];
  integral-=w*std::log(s*(1-s)+_eps);volume+=w;
 }
 const Real mean=integral/volume;_min=std::min(_min,mean);_max=std::max(_max,mean);
}
void EGEntropySpread::finalize(){gatherMin(_min);gatherMax(_max);}
void EGEntropySpread::threadJoin(const UserObject & other)
{
 const auto & p=dynamic_cast<const EGEntropySpread &>(other);_min=std::min(_min,p._min);_max=std::max(_max,p._max);
}
