// Check or solve an exported linear system without changing the MOOSE model.
// The independent residual always uses the loaded operator and right-hand side.
#include <petscksp.h>
#include <cmath>

int main(int argc, char ** argv)
{
  PetscCall(PetscInitialize(&argc, &argv, nullptr, nullptr));
  MPI_Comm comm = PETSC_COMM_WORLD;
  char matrix_file[PETSC_MAX_PATH_LEN] = "";
  char rhs_file[PETSC_MAX_PATH_LEN] = "";
  char solution_file[PETSC_MAX_PATH_LEN] = "";
  PetscBool matrix_set = PETSC_FALSE, rhs_set = PETSC_FALSE, solution_set = PETSC_FALSE;
  PetscBool self_test = PETSC_FALSE, solve = PETSC_FALSE, bad_solution = PETSC_FALSE;
  PetscCall(PetscOptionsGetString(nullptr, nullptr, "-matrix_file", matrix_file,
                                sizeof(matrix_file), &matrix_set));
  PetscCall(PetscOptionsGetString(nullptr, nullptr, "-rhs_file", rhs_file,
                                sizeof(rhs_file), &rhs_set));
  PetscCall(PetscOptionsGetString(nullptr, nullptr, "-solution_file", solution_file,
                                sizeof(solution_file), &solution_set));
  PetscCall(PetscOptionsGetBool(nullptr, nullptr, "-self_test", &self_test, nullptr));
  PetscCall(PetscOptionsGetBool(nullptr, nullptr, "-solve", &solve, nullptr));
  PetscCall(PetscOptionsGetBool(nullptr, nullptr, "-bad_solution", &bad_solution, nullptr));
  PetscCheck(self_test || (matrix_set && rhs_set && (solution_set || solve)), comm,
             PETSC_ERR_USER_INPUT, "Require matrix/RHS and solution or solve, or self_test.");
  Mat A;
  Vec x, b, residual, reference = nullptr;
  PetscViewer viewer;
  if (self_test)
  {
    const PetscInt n = 12;
    PetscCall(MatCreateAIJ(comm, PETSC_DECIDE, PETSC_DECIDE, n, n, 3, nullptr, 3, nullptr, &A));
    PetscInt lo, hi;
    PetscCall(MatGetOwnershipRange(A, &lo, &hi));
    for (PetscInt i = lo; i < hi; ++i)
    {
      PetscCall(MatSetValue(A, i, i, 2., INSERT_VALUES));
      if (i > 0) PetscCall(MatSetValue(A, i, i-1, -1., INSERT_VALUES));
      if (i+1 < n) PetscCall(MatSetValue(A, i, i+1, -1., INSERT_VALUES));
    }
    PetscCall(MatAssemblyBegin(A, MAT_FINAL_ASSEMBLY));
    PetscCall(MatAssemblyEnd(A, MAT_FINAL_ASSEMBLY));
    PetscCall(MatCreateVecs(A, &x, &b));
    PetscCall(VecDuplicate(x, &reference));
    PetscCall(VecGetOwnershipRange(reference, &lo, &hi));
    for (PetscInt i = lo; i < hi; ++i)
      PetscCall(VecSetValue(reference, i, (i+1.)*(n-i), INSERT_VALUES));
    PetscCall(VecAssemblyBegin(reference));
    PetscCall(VecAssemblyEnd(reference));
    // The analytical second difference of this quadratic is exactly two.
    PetscCall(VecSet(b, 2.));
  }
  else
  {
    PetscCall(MatCreate(comm, &A));
    PetscCall(MatSetFromOptions(A));
    PetscCall(PetscViewerBinaryOpen(comm, matrix_file, FILE_MODE_READ, &viewer));
    PetscCall(MatLoad(A, viewer));
    PetscCall(PetscViewerDestroy(&viewer));
    PetscCall(MatCreateVecs(A, &x, &b));
    PetscCall(PetscViewerBinaryOpen(comm, rhs_file, FILE_MODE_READ, &viewer));
    PetscCall(VecLoad(b, viewer));
    PetscCall(PetscViewerDestroy(&viewer));
    if (solution_set)
    {
      PetscCall(VecDuplicate(x, &reference));
      PetscCall(PetscViewerBinaryOpen(comm, solution_file, FILE_MODE_READ, &viewer));
      PetscCall(VecLoad(reference, viewer));
      PetscCall(PetscViewerDestroy(&viewer));
    }
  }
  PetscInt rows, cols;
  PetscCall(MatGetSize(A, &rows, &cols));
  PetscCheck(rows == cols, comm, PETSC_ERR_ARG_SIZ, "Require a square exported operator.");
  KSPConvergedReason reason = KSP_CONVERGED_ITERATING;
  PetscInt iterations = 0;
  if (solve)
  {
    KSP ksp;
    PetscCall(KSPCreate(comm, &ksp));
    PetscCall(KSPSetOperators(ksp, A, A));
    PetscCall(KSPSetType(ksp, KSPFGMRES));
    PetscCall(KSPSetNormType(ksp, KSP_NORM_UNPRECONDITIONED));
    PetscCall(KSPSetTolerances(ksp, 1e-11, 1e-16, PETSC_DEFAULT, 100));
    PetscCall(KSPSetFromOptions(ksp));
    PetscCall(VecSet(x, 0.));
    PetscCall(KSPSolve(ksp, b, x));
    PetscCall(KSPGetConvergedReason(ksp, &reason));
    PetscCall(KSPGetIterationNumber(ksp, &iterations));
    PetscCall(KSPDestroy(&ksp));
  }
  else
    PetscCall(VecCopy(reference, x));
  if (bad_solution) PetscCall(VecSet(x, 0.));
  PetscCall(VecDuplicate(b, &residual));
  PetscCall(MatMult(A, x, residual));
  PetscCall(VecAXPY(residual, -1., b));
  PetscReal rhs_norm, residual_norm, solution_difference = 0.;
  PetscCall(VecNorm(b, NORM_2, &rhs_norm));
  PetscCall(VecNorm(residual, NORM_2, &residual_norm));
  if (reference)
  {
    Vec difference;
    PetscCall(VecDuplicate(x, &difference));
    PetscCall(VecWAXPY(difference, -1., reference, x));
    PetscCall(VecNorm(difference, NORM_2, &solution_difference));
    PetscCall(VecDestroy(&difference));
  }
  MatInfo info;
  PetscCall(MatGetInfo(A, MAT_GLOBAL_SUM, &info));
  const PetscReal gate = PetscMax(1e-16, 1e-11*rhs_norm);
  const bool passed = std::isfinite(residual_norm) && residual_norm <= gate && (!solve || reason > 0);
  PetscCall(PetscPrintf(comm,
    "SAVED_SYSTEM {\"rows\":%" PetscInt_FMT ",\"columns\":%" PetscInt_FMT
    ",\"nonzeros\":%.0f,\"rhs_norm\":%.17e,\"residual_norm\":%.17e,\"gate\":%.17e,"
    "\"solution_difference_norm\":%.17e,\"iterations\":%" PetscInt_FMT
    ",\"reason\":%d,\"passed\":%s}\n", rows, cols, info.nz_used,
    static_cast<double>(rhs_norm), static_cast<double>(residual_norm), static_cast<double>(gate),
    static_cast<double>(solution_difference), iterations, static_cast<int>(reason), passed ? "true" : "false"));
  PetscCall(VecDestroy(&residual));
  PetscCall(VecDestroy(&reference));
  PetscCall(VecDestroy(&x));
  PetscCall(VecDestroy(&b));
  PetscCall(MatDestroy(&A));
  PetscCall(PetscFinalize());
  return passed ? 0 : 2;
}
