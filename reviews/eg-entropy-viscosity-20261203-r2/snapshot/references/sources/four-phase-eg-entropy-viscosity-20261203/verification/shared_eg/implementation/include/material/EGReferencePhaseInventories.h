#pragma once
#include "ADMaterial.h"
/** Raw reference phase masses with self-contained stateful initialization.
 * Current/old values use identical primitive fields and EOS, avoiding an
 * uninitialized non-stateful upstream material during initQpStatefulProperties.
 * Two-dimensional plane strain; rigid RZ tests have zero displacement.
 */
class EGReferencePhaseInventories : public ADMaterial
{
public:
 static InputParameters validParams();
 EGReferencePhaseInventories(const InputParameters & parameters);
protected:
 void computeQpProperties() override;
 void initQpStatefulProperties() override { computeQpProperties(); }
 const ADVariableValue &_phi, &_S, &_Se, &_p, &_pe, &_rho;
 const ADVariableGradient &_ux, &_uy;
 const Real _pd, _sr, _snr, _d, _eps, _RT;
 ADMaterialProperty<Real> &_liquid, &_gas;
};
