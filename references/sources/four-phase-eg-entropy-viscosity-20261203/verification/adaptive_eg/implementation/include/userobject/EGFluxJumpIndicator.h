#pragma once
#include "InternalSideUserObject.h"
#include <map>
// Facet part of the distributional liquid-transport residual (reference frame).
class EGFluxJumpIndicator : public InternalSideUserObject
{
public:
 static InputParameters validParams();
 EGFluxJumpIndicator(const InputParameters &);
 void initialize() override { _rates.clear(); }
 void execute() override;
 void finalize() override;
 void threadJoin(const UserObject &) override;
 Real rate(dof_id_type id) const { auto i=_rates.find(id);return i==_rates.end()?0:i->second; }
private:
 const ADMaterialProperty<RealVectorValue> & _W, & _Wn;
 const ADMaterialProperty<Real> & _rho, & _rhon, & _J, & _Jn;
 const VariableValue & _phi, & _phin, & _S, & _Sn, & _Se, & _Sen;
 const MaterialProperty<RealVectorValue> & _a, & _an;
 std::map<dof_id_type,Real> _rates;
};
