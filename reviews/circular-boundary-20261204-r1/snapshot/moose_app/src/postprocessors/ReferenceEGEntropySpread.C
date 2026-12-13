// SPDX-License-Identifier: Apache-2.0
// Adapted from the pinned four-phase EG entropy-spread postprocessor.
#include "ReferenceEGEntropySpread.h"
#include <algorithm>
#include <cmath>
#include <limits>
registerMooseObject("FourPhaseFractureApp", ReferenceEGEntropySpread);
InputParameters ReferenceEGEntropySpread::validParams()
{
 auto p=ElementPostprocessor::validParams();
 p.addRequiredCoupledVar("saturation","Continuous saturation.");p.addRequiredCoupledVar("saturation_enrichment","Raw enrichment.");
 p.addParam<Real>("eps_E",1e-4,"Entropy regularization.");p.addParam<Real>("norm_floor",1e-8,"Normalization floor.");
 p.addClassDescription("Entropy spread computed directly from current raw fields before the viscosity auxiliary; avoids stale entropy auxiliary values.");return p;
}
ReferenceEGEntropySpread::ReferenceEGEntropySpread(const InputParameters & p):ElementPostprocessor(p),_S(coupledValue("saturation")),_Se(coupledValue("saturation_enrichment")),_eps(getParam<Real>("eps_E")),_floor(getParam<Real>("norm_floor")) {}
void ReferenceEGEntropySpread::initialize(){_min=std::numeric_limits<Real>::max();_max=-_min;}
void ReferenceEGEntropySpread::execute()
{
 Real integral=0,volume=0;
 for(unsigned int q=0;q<_qrule->n_points();++q)
 {
  const Real s=std::clamp(_S[q]+_Se[q],0.0,1.0);const Real w=_JxW[q]*_coord[q];
  integral-=w*std::log(s*(1-s)+_eps);volume+=w;
 }
 const Real mean=integral/volume;_min=std::min(_min,mean);_max=std::max(_max,mean);
}
void ReferenceEGEntropySpread::finalize(){gatherMin(_min);gatherMax(_max);}
void ReferenceEGEntropySpread::threadJoin(const UserObject & other)
{
 const auto & p=dynamic_cast<const ReferenceEGEntropySpread &>(other);_min=std::min(_min,p._min);_max=std::max(_max,p._max);
}
