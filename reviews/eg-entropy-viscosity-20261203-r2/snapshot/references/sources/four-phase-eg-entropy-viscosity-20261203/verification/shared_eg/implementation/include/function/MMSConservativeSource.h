#pragma once
#include "Function.h"
#include "FunctionInterface.h"

/** Convert the manufactured primitive residual to phase mass form.
 * The optional BE storage correction isolates spatial error without changing
 * the production time integrator. See eq:eg_mass_step and eq:mms_mass_source.
 */
class MMSConservativeSource : public Function, protected FunctionInterface
{
public:
  static InputParameters validParams();
  MMSConservativeSource(const InputParameters & parameters);
  using Function::value;
  Real value(Real t, const Point & p) const override;
private:
  const bool _overall;
  const bool _discrete;
  const Function & _primitive;
  const Function & _phi_source;
  const Function & _rho_source;
  const Function & _phi;
  const Function & _S;
  const Function & _rho;
  const Function & _p;
  const Function & _uxx;
  const Function & _uxy;
  const Function & _uyx;
  const Function & _uyy;
  Real inventory(Real t, const Point & p) const;
  Real inventoryRate(Real t, const Point & p) const;
  const Real _pd, _sr, _d, _RT;
};
