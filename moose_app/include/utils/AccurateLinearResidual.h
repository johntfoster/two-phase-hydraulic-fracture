// SPDX-License-Identifier: Apache-2.0
#pragma once

#include <petscksp.h>
#include <algorithm>
#include <cmath>
#include <limits>
#include <type_traits>

namespace AccurateLinearResidual
{
static_assert(std::is_same<PetscScalar, double>::value,
              "This residual evaluator requires the pinned real binary64 PETSc build.");
static_assert(sizeof(__float128) == 16, "Quadruple accumulation is required.");

struct Workspace
{
  Vec residual = nullptr;
  Vec error = nullptr;
  Vec global_solution = nullptr;
  VecScatter scatter = nullptr;
};

struct Result
{
  PetscReal norm, error_bound, upper_bound, rhs_norm;
};

inline PetscErrorCode destroy(Workspace & w)
{
  PetscFunctionBegin;
  PetscCall(VecScatterDestroy(&w.scatter));
  PetscCall(VecDestroy(&w.global_solution));
  PetscCall(VecDestroy(&w.residual));
  PetscCall(VecDestroy(&w.error));
  PetscFunctionReturn(PETSC_SUCCESS);
}

inline PetscErrorCode create(Vec solution, Vec rhs, Workspace & w)
{
  PetscFunctionBegin;
  PetscCall(destroy(w));
  PetscCall(VecDuplicate(rhs, &w.residual));
  PetscCall(VecDuplicate(rhs, &w.error));
  PetscCall(VecScatterCreateToAll(solution, &w.scatter, &w.global_solution));
  PetscFunctionReturn(PETSC_SUCCESS);
}

// Scaling before squaring avoids overflow and underflow in norm evaluation.
inline PetscErrorCode norms(Vec a, Vec b, PetscReal & anorm, PetscReal & bnorm)
{
  PetscFunctionBegin;
  PetscInt n;
  PetscCall(VecGetLocalSize(a, &n));
  const PetscScalar * av, * bv;
  PetscCall(VecGetArrayRead(a, &av));
  PetscCall(VecGetArrayRead(b, &bv));
  PetscReal local_max[2] = {0., 0.}, global_max[2], sums[2] = {0., 0.}, global_sums[2];
  for (PetscInt i = 0; i < n; ++i)
  {
    local_max[0] = std::max(local_max[0], std::abs(av[i]));
    local_max[1] = std::max(local_max[1], std::abs(bv[i]));
  }
  const auto comm = PetscObjectComm((PetscObject)a);
  PetscCallMPI(MPI_Allreduce(local_max, global_max, 2, MPIU_REAL, MPI_MAX, comm));
  for (PetscInt i = 0; i < n; ++i)
  {
    if (global_max[0]) sums[0] += (av[i]/global_max[0])*(av[i]/global_max[0]);
    if (global_max[1]) sums[1] += (bv[i]/global_max[1])*(bv[i]/global_max[1]);
  }
  PetscCallMPI(MPI_Allreduce(sums, global_sums, 2, MPIU_REAL, MPI_SUM, comm));
  anorm = global_max[0]*std::sqrt(global_sums[0]);
  bnorm = global_max[1]*std::sqrt(global_sums[1]);
  PetscCall(VecRestoreArrayRead(b, &bv));
  PetscCall(VecRestoreArrayRead(a, &av));
  PetscFunctionReturn(PETSC_SUCCESS);
}

inline PetscErrorCode evaluate(Mat A, Vec x, Vec b, Workspace & w, Result & result)
{
  PetscFunctionBegin;
  const auto comm = PetscObjectComm((PetscObject)A);
  PetscInt rows, columns, nx, nb, lo, hi, blo, bhi;
  PetscCall(MatGetSize(A, &rows, &columns));
  PetscCall(VecGetSize(x, &nx));
  PetscCall(VecGetSize(b, &nb));
  PetscCall(MatGetOwnershipRange(A, &lo, &hi));
  PetscCall(VecGetOwnershipRange(b, &blo, &bhi));
  PetscCheck(rows == nb && columns == nx && lo == blo && hi == bhi,
             comm, PETSC_ERR_ARG_SIZ, "Residual matrix/vector layouts disagree.");
  PetscCall(VecScatterBegin(w.scatter, x, w.global_solution, INSERT_VALUES, SCATTER_FORWARD));
  PetscCall(VecScatterEnd(w.scatter, x, w.global_solution, INSERT_VALUES, SCATTER_FORWARD));
  const PetscScalar * xv, * bv;
  PetscScalar * rv, * ev;
  PetscCall(VecGetArrayRead(w.global_solution, &xv));
  PetscCall(VecGetArrayRead(b, &bv));
  PetscCall(VecGetArray(w.residual, &rv));
  PetscCall(VecGetArray(w.error, &ev));
  const __float128 quad_eps = (__float128)std::ldexp(1., -112);
  const PetscReal eps = std::numeric_limits<PetscReal>::epsilon();
  for (PetscInt i = lo; i < hi; ++i)
  {
    PetscInt count;
    const PetscInt * index;
    const PetscScalar * value;
    PetscCall(MatGetRow(A, i, &count, &index, &value));
    __float128 sum = -(__float128)bv[i-lo];
    __float128 magnitude = sum < 0 ? -sum : sum;
    for (PetscInt j = 0; j < count; ++j)
    {
      const __float128 product = (__float128)value[j]*(__float128)xv[index[j]];
      sum += product;
      magnitude += product < 0 ? -product : product;
    }
    const __float128 z = (__float128)(count+2)*quad_eps;
    const __float128 gamma = z/(1-z);
    const __float128 absolute_sum = sum < 0 ? -sum : sum;
    const __float128 bound = gamma*magnitude/(1-gamma) +
                            (__float128)eps*absolute_sum/(1-(__float128)eps);
    rv[i-lo] = (PetscScalar)sum;
    ev[i-lo] = std::nextafter((PetscReal)bound, std::numeric_limits<PetscReal>::infinity());
    PetscCheck(std::isfinite(rv[i-lo]) && std::isfinite(ev[i-lo]), comm, PETSC_ERR_FP,
               "Nonfinite residual or rounding-error bound.");
    PetscCall(MatRestoreRow(A, i, &count, &index, &value));
  }
  PetscCall(VecRestoreArray(w.error, &ev));
  PetscCall(VecRestoreArray(w.residual, &rv));
  PetscCall(VecRestoreArrayRead(b, &bv));
  PetscCall(VecRestoreArrayRead(w.global_solution, &xv));
  PetscReal error_norm;
  PetscCall(norms(w.residual, w.error, result.norm, error_norm));
  PetscMPIInt ranks;
  PetscCallMPI(MPI_Comm_size(comm, &ranks));
  const PetscReal z = (3.*rows+4.*ranks+40.)*eps;
  PetscCheck(z < .25, comm, PETSC_ERR_SUP, "Norm error bound exceeds supported size.");
  const PetscReal gamma = z/(1-z);
  result.upper_bound = std::nextafter((result.norm+error_norm)/(1-gamma),
                                     std::numeric_limits<PetscReal>::infinity());
  result.error_bound = result.upper_bound-result.norm;
  PetscCall(VecNorm(b, NORM_2, &result.rhs_norm));
  PetscFunctionReturn(PETSC_SUCCESS);
}
}
