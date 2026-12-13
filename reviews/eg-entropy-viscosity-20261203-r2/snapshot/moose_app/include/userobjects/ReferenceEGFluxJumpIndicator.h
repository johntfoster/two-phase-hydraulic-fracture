// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "InternalSideUserObject.h"
#include <map>
class ReferenceEGFluxJumpIndicator : public InternalSideUserObject
{
public:
 static InputParameters validParams();
 ReferenceEGFluxJumpIndicator(const InputParameters &);
 void initialize() override { _rates.clear(); }
 void execute() override;
 void finalize() override;
 void threadJoin(const UserObject &) override;
 Real rate(dof_id_type id) const { auto it=_rates.find(id);return it==_rates.end()?0:it->second; }
private:
 const ADMaterialProperty<RealVectorValue> & _negative_flux, & _neighbor_flux;
 const ADMaterialProperty<Real> & _rho, & _neighbor_rho, & _J, & _neighbor_J, & _phi, & _neighbor_phi;
 const VariableValue & _S, & _neighbor_S, & _enrichment, & _neighbor_enrichment;
 const MaterialProperty<RealVectorValue> & _speed, & _neighbor_speed;
 std::map<dof_id_type,Real> _rates;
};
