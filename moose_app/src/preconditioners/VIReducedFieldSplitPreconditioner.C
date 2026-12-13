// SPDX-License-Identifier: Apache-2.0
#include "VIReducedFieldSplitPreconditioner.h"
#include "NonlinearSystemBase.h"
#include "libmesh/petsc_nonlinear_solver.h"
#include <petsc/private/dmimpl.h>
#include <algorithm>
#include <vector>

registerMooseObject("FourPhaseFractureApp", VIReducedFieldSplitPreconditioner);

struct VIReducedFieldSplitPreconditioner::TrueResidualContext
{
  void * default_context = nullptr;
  Vec work = nullptr;
  Vec residual = nullptr;
};

InputParameters
VIReducedFieldSplitPreconditioner::validParams()
{
  auto params = FieldSplitPreconditioner::validParams();
  params.addClassDescription("Maps flat field splits into the reduced-space damage-bound system. "
                             "Use algebraic block solvers without nested physics DMs.");
  params.addParam<bool>("enforce_true_linear_residual", false,
                       "Use the explicitly recomputed unpreconditioned linear residual for "
                       "convergence. Requires right preconditioning and a zero initial guess.");
  return params;
}

VIReducedFieldSplitPreconditioner::VIReducedFieldSplitPreconditioner(
    const InputParameters & parameters)
  : FieldSplitPreconditioner(parameters),
    _enforce_true_linear_residual(getParam<bool>("enforce_true_linear_residual"))
{
}

VIReducedFieldSplitPreconditioner::~VIReducedFieldSplitPreconditioner()
{
  clearFullDecomposition();
}

void
VIReducedFieldSplitPreconditioner::clearFullDecomposition()
{
  for (auto & field : _full_fields)
    LibmeshPetscCall(ISDestroy(&field));
  _full_fields.clear();
  _field_names.clear();
}

void
VIReducedFieldSplitPreconditioner::setupDM()
{
  FieldSplitPreconditioner::setupDM();
  auto * solver = libMesh::cast_ptr<libMesh::PetscNonlinearSolver<Number> *>(_nl.nonlinearSolver());
  _snes = solver->snes(prefix().c_str());
  if (_enforce_true_linear_residual)
  {
    KSP ksp;
    KSPConvergenceTestFn * test;
    void * context;
    PetscCtxDestroyFn * destroy;
    LibmeshPetscCall(SNESGetKSP(_snes, &ksp));
    LibmeshPetscCall(KSPGetConvergenceTest(ksp, &test, &context, &destroy));
    if (test != trueResidualConvergence)
    {
      auto * state = new TrueResidualContext;
      LibmeshPetscCall(KSPConvergedDefaultCreate(&state->default_context));
      LibmeshPetscCall(KSPSetConvergenceTest(
          ksp, trueResidualConvergence, state, destroyTrueResidualContext));
    }
  }
  DM dm;
  LibmeshPetscCall(SNESGetDM(_snes, &dm));
  PetscContainer existing = nullptr;
  LibmeshPetscCall(PetscObjectQuery(
      reinterpret_cast<PetscObject>(dm), "fracture_vi_reduced_split", reinterpret_cast<PetscObject *>(&existing)));
  if (existing)
    return;

  clearFullDecomposition();
  _original_decomposition = dm->ops->createfielddecomposition;
  if (!_original_decomposition)
    mooseError("The full-system field decomposition is unavailable.");
  PetscContainer context;
  LibmeshPetscCall(PetscContainerCreate(PetscObjectComm(reinterpret_cast<PetscObject>(dm)), &context));
  LibmeshPetscCall(PetscContainerSetPointer(context, this));
  LibmeshPetscCall(PetscObjectCompose(reinterpret_cast<PetscObject>(dm),
                                    "fracture_vi_reduced_split",
                                    reinterpret_cast<PetscObject>(context)));
  LibmeshPetscCall(PetscContainerDestroy(&context));
  dm->ops->createfielddecomposition = reducedDecomposition;
}

PetscErrorCode
VIReducedFieldSplitPreconditioner::trueResidualConvergence(
    KSP ksp, PetscInt iteration, PetscReal, KSPConvergedReason * reason, void * context)
{
  PetscFunctionBegin;
  auto * state = static_cast<TrueResidualContext *>(context);
  if (!iteration)
  {
    KSPNormType norm_type;
    PCSide side;
    PetscBool nonzero_guess;
    PetscCall(KSPGetNormType(ksp, &norm_type));
    PetscCall(KSPGetPCSide(ksp, &side));
    PetscCall(KSPGetInitialGuessNonzero(ksp, &nonzero_guess));
    PetscCheck(norm_type == KSP_NORM_UNPRECONDITIONED && side == PC_RIGHT && !nonzero_guess,
               PetscObjectComm(reinterpret_cast<PetscObject>(ksp)), PETSC_ERR_SUP,
               "True residual convergence requires right preconditioning, an unpreconditioned "
               "norm and a zero initial guess.");
    Vec rhs;
    PetscCall(KSPGetRhs(ksp, &rhs));
    PetscCall(VecDestroy(&state->work));
    PetscCall(VecDestroy(&state->residual));
    PetscCall(VecDuplicate(rhs, &state->work));
    PetscCall(VecDuplicate(rhs, &state->residual));
    PetscCall(PetscPrintf(PetscObjectComm(reinterpret_cast<PetscObject>(ksp)),
                          "VI field split: true linear residual convergence enabled\n"));
  }
  Vec residual;
  PetscReal norm;
  PetscCall(KSPBuildResidual(ksp, state->work, state->residual, &residual));
  PetscCall(VecNorm(residual, NORM_2, &norm));
  PetscCall(KSPConvergedDefault(ksp, iteration, norm, reason, state->default_context));
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode
VIReducedFieldSplitPreconditioner::destroyTrueResidualContext(void ** context)
{
  PetscFunctionBegin;
  auto * state = static_cast<TrueResidualContext *>(*context);
  PetscCall(VecDestroy(&state->work));
  PetscCall(VecDestroy(&state->residual));
  PetscCall(KSPConvergedDefaultDestroy(&state->default_context));
  delete state;
  *context = nullptr;
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode
VIReducedFieldSplitPreconditioner::reducedDecomposition(
    DM dm, PetscInt * count, char *** names, IS ** fields, DM ** children)
{
  PetscFunctionBegin;
  PetscContainer container;
  PetscCall(PetscObjectQuery(reinterpret_cast<PetscObject>(dm),
                            "fracture_vi_reduced_split",
                            reinterpret_cast<PetscObject *>(&container)));
  VIReducedFieldSplitPreconditioner * self;
  PetscCall(PetscContainerGetPointer(container, reinterpret_cast<void **>(&self)));
  // MOOSE's full field definitions are fixed for this DM. Its child setup is
  // not repeatable, so retain those definitions, never a reduced active set.
  if (self->_full_fields.empty())
  {
    PetscInt full_count;
    char ** full_names;
    IS * full_fields;
    DM * full_children;
    PetscCall(self->_original_decomposition(
        dm, &full_count, &full_names, &full_fields, &full_children));
    for (PetscInt field = 0; field < full_count; ++field)
    {
      self->_full_fields.push_back(full_fields[field]);
      self->_field_names.emplace_back(full_names[field]);
      PetscCall(PetscFree(full_names[field]));
      // Algebraic block solvers obtain vectors from their reduced matrices.
      if (full_children)
        PetscCall(DMDestroy(&full_children[field]));
    }
    PetscCall(PetscFree(full_names));
    PetscCall(PetscFree(full_fields));
    PetscCall(PetscFree(full_children));
  }
  *count = self->_full_fields.size();
  PetscCall(PetscMalloc1(*count, fields));
  if (names)
    PetscCall(PetscMalloc1(*count, names));
  if (children)
    *children = nullptr;
  for (PetscInt field = 0; field < *count; ++field)
  {
    (*fields)[field] = self->_full_fields[field];
    PetscCall(PetscObjectReference(reinterpret_cast<PetscObject>((*fields)[field])));
    if (names)
      PetscCall(PetscStrallocpy(self->_field_names[field].c_str(), &(*names)[field]));
  }

  PetscBool reduced_space;
  PetscCall(PetscObjectTypeCompare(
      reinterpret_cast<PetscObject>(self->_snes), SNESVINEWTONRSLS, &reduced_space));
  if (!reduced_space)
    PetscFunctionReturn(PETSC_SUCCESS);
  IS inactive = nullptr;
  PetscCall(SNESVIGetInactiveSet(self->_snes, &inactive));
  if (!inactive)
    PetscFunctionReturn(PETSC_SUCCESS);

  const MPI_Comm comm = PetscObjectComm(reinterpret_cast<PetscObject>(dm));
  PetscInt local_size, global_size, offset;
  const PetscInt * inactive_indices;
  PetscCall(ISGetLocalSize(inactive, &local_size));
  PetscCall(ISGetSize(inactive, &global_size));
  PetscCall(ISGetIndices(inactive, &inactive_indices));
  // PETSc retains the original ownership and ascending order in its inactive set.
  for (PetscInt i = 1; i < local_size; ++i)
    PetscCheck(inactive_indices[i - 1] < inactive_indices[i], comm, PETSC_ERR_ARG_WRONG,
               "The local inactive indices must be strictly increasing.");
  PetscCallMPI(MPI_Scan(&local_size, &offset, 1, MPIU_INT, MPI_SUM, comm));
  offset -= local_size;
  std::vector<unsigned char> seen(local_size, 0);
  PetscInt full_local_size = 0;
  for (PetscInt field = 0; field < *count; ++field)
  {
    PetscInt size;
    const PetscInt * indices;
    PetscCall(ISGetLocalSize((*fields)[field], &size));
    PetscCall(ISGetIndices((*fields)[field], &indices));
    full_local_size += size;
    std::vector<PetscInt> mapped;
    for (PetscInt i = 0; i < size; ++i)
    {
      // An empty inactive set is valid on a rank whose variables are all bound.
      if (!local_size)
        continue;
      const auto * found = std::lower_bound(inactive_indices, inactive_indices + local_size, indices[i]);
      if (found == inactive_indices + local_size || *found != indices[i])
        continue;
      const PetscInt position = found - inactive_indices;
      PetscCheck(!seen[position], comm, PETSC_ERR_ARG_WRONG,
                 "The reduced field splits overlap.");
      seen[position] = 1;
      mapped.push_back(offset + position);
    }
    PetscCall(ISRestoreIndices((*fields)[field], &indices));
    IS compact;
    PetscCall(ISCreateGeneral(comm, mapped.size(), mapped.data(), PETSC_COPY_VALUES, &compact));
    PetscCall(ISDestroy(&(*fields)[field]));
    (*fields)[field] = compact;
  }
  for (const auto present : seen)
    PetscCheck(present, comm, PETSC_ERR_ARG_WRONG, "The reduced field splits omit an inactive index.");
  PetscCall(ISRestoreIndices(inactive, &inactive_indices));

  PetscInt full_global_size;
  PetscCallMPI(MPI_Allreduce(&full_local_size, &full_global_size, 1, MPIU_INT, MPI_SUM, comm));
  PetscCall(PetscPrintf(comm,
                        "VI field split: full=%" PetscInt_FMT " inactive=%" PetscInt_FMT
                        " fields=%" PetscInt_FMT " partition=complete\n",
                        full_global_size, global_size, *count));
  PetscFunctionReturn(PETSC_SUCCESS);
}
