// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADKernel.h"
#include <array>
class FourPhaseRow1D : public ADKernel
{
public:
 static InputParameters validParams();
 FourPhaseRow1D(const InputParameters &);
protected:
 ADReal computeQpResidual() override;
 unsigned int _row;
 std::array<const ADVariableValue *,4> _m,_mdot,_phi;
 std::array<const ADVariableValue *,3> _v,_vdot;
 std::array<const ADVariableGradient *,3> _gv;
 const ADVariableValue &_udot,&_ddot,&_taudot,&_rate,&_pg,&_pw;
 const ADVariableGradient &_gpg,&_gpw,&_gtau;
 const ADMaterialProperty<Real> &_F,&_P,&_Y,&_Xi;
 std::array<const ADMaterialProperty<Real> *,4> _mu,_pressure,_fraction;
 std::vector<Real> _nu,_drag;
 Real _kinetic,_beta,_gravity;
 const Function * _forcing;
};
