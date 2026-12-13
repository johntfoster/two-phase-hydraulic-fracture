// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "AuxKernel.h"
#include "ReferenceEGFluxJumpIndicator.h"
#include "ReferenceEGPointMassSource.h"
class ReferenceEGEntropyViscosityAux : public AuxKernel
{
public:
 static InputParameters validParams();
 ReferenceEGEntropyViscosityAux(const InputParameters &);
protected:
 Real computeValue() override;
 const VariableValue & _S, & _enrichment;
 const ADMaterialProperty<RealVectorValue> & _negative_flux;
 const ADMaterialProperty<Real> & _rho, & _phi, & _J, & _mass;
 const MaterialProperty<Real> & _old_mass;
 const MaterialProperty<RealVectorValue> & _speed;
 const ADMaterialProperty<Real> * const _source;
 std::vector<const ReferenceEGPointMassSource *> _point_sources;
 const PostprocessorValue & _spread;
 const ReferenceEGFluxJumpIndicator & _jumps;
 const Real _lambda_entropy, _lambda_linear, _epsilon, _porosity_floor;
 const MooseEnum _quantity;
};
