// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "FieldSplitPreconditioner.h"

/** Maps full field indices into the current damage-bound reduced system. */
class VIReducedFieldSplitPreconditioner : public FieldSplitPreconditioner
{
public:
  static InputParameters validParams();
  VIReducedFieldSplitPreconditioner(const InputParameters & parameters);
  ~VIReducedFieldSplitPreconditioner() override;
  void setupDM() override;

private:
  using Decomposition = PetscErrorCode (*)(DM, PetscInt *, char ***, IS **, DM **);
  static PetscErrorCode reducedDecomposition(DM dm,
                                              PetscInt * count,
                                              char *** names,
                                              IS ** fields,
                                              DM ** children);
  struct TrueResidualContext;
  static PetscErrorCode trueResidualConvergence(
      KSP ksp, PetscInt iteration, PetscReal estimate, KSPConvergedReason * reason, void * context);
  static PetscErrorCode destroyTrueResidualContext(void ** context);

  Decomposition _original_decomposition = nullptr;
  SNES _snes = nullptr;
  std::vector<IS> _full_fields;
  std::vector<std::string> _field_names;
  const bool _enforce_true_linear_residual;
  void clearFullDecomposition();
};
