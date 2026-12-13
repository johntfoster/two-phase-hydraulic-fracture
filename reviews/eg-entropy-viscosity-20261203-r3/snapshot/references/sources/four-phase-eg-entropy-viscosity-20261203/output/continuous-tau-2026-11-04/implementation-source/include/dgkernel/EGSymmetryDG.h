// EGSymmetryDG.h
//
// The SIPG symmetry (adjoint-consistency) term of an Enriched-Galerkin
// interior-penalty form, contributed to the CONTINUOUS rows.
//
// For the EG space u_hat = u_cg + u_enr, v_hat = v_cg + v_enr with a P0
// enrichment, the interior-penalty bilinear form splits as
//
//   consistency:  -int {{M grad u_hat . n}} [[v_hat]]
//   symmetry:     +eps int {{M grad v_hat . n}} [[u_hat]]
//   penalty:      +int (sigma/h) {{n.M.n}} [[u_hat]] [[v_hat]]
//
// Because the enrichment is CONSTANT MONOMIAL, grad(u_enr) = grad(v_enr) = 0
// and [[u_cg]] = [[v_cg]] = 0. Hence:
//
//   * consistency and penalty involve [[v_hat]] = [[v_enr]] -> ENRICHMENT rows
//     (supplied by EGDarcyFluxDG / SaturationEntropyDiffusionDG), and
//   * symmetry involves grad(v_hat) = grad(v_cg) -> CONTINUOUS rows, which is
//     what THIS kernel supplies.
//
// Without it the symmetry term is identically zero -- the epsilon parameter on
// those kernels is a no-op and the scheme is IIPG, not SIPG, regardless of what
// epsilon is set to. IIPG is still consistent and stable for large enough
// penalty, but it is not adjoint consistent, so the L2 error loses its optimal
// rate (typically h^p instead of h^{p+1}). That matters for a mesh study.
//
// The jump [[u_hat]] = [[u_enr]] is read from the coupled enrichment variable.
#pragma once

#include "ADDGKernel.h"

class EGSymmetryDG : public ADDGKernel
{
public:
  static InputParameters validParams();
  EGSymmetryDG(const InputParameters & parameters);

protected:
  ADReal computeQpResidual(Moose::DGResidualType type) override;

  /// Enrichment whose jump drives the term ([[u_hat]] = [[u_enr]]).
  const ADVariableValue & _enr;
  const ADVariableValue & _enr_neighbor;

  /// Optional tensor mobility M (pressure form). If absent a scalar is used.
  const ADMaterialProperty<RankTwoTensor> * _M;
  const ADMaterialProperty<RankTwoTensor> * _M_neighbor;

  /// Optional scalar coefficient (entropy-viscosity form, an aux variable).
  const VariableValue * _mu;
  const VariableValue * _mu_neighbor;

  /// Density converts entropy diffusion to the overall liquid mass flux.
  const ADMaterialProperty<Real> * _rho_f;
  const ADMaterialProperty<Real> * _rho_f_neighbor;

  const Real _epsilon;
};
