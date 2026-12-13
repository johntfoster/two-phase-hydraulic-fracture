/* Read the linked PETSc VI defaults and exercise its active-set rule.
 * This standalone diagnostic assembles no MOOSE or physical residual.
 * The private header is intentional: record the exact linked version.
 */
#include <petsc/private/snesimpl.h>

static PetscErrorCode identity(SNES snes, Vec x, Vec f, void *context)
{
  (void)snes;
  (void)context;
  return VecCopy(x, f);
}

int main(int argc, char **argv)
{
  SNES snes;
  Vec x, f, lower, upper;
  IS active;
  PetscInt count, major, minor, subminor, release;
  const PetscInt *indices;
  PetscReal norm;
  const PetscScalar values[] = {0., 5e-9, 2e-8, 1.-5e-9, 1.-2e-8, 0., 1., .5};
  const PetscScalar residuals[] = {2., 3., 5., -7., -11., -13., 17., 19.};
  PetscCall(PetscInitialize(&argc, &argv, NULL, NULL));
  PetscCall(SNESCreate(PETSC_COMM_SELF, &snes));
  PetscCall(SNESSetType(snes, SNESVINEWTONRSLS));
  const PetscReal default_tolerance = snes->vizerotolerance;
  PetscCall(SNESSetFromOptions(snes));
  PetscCall(VecCreateSeq(PETSC_COMM_SELF, 8, &x));
  PetscCall(VecDuplicate(x, &f));
  PetscCall(VecDuplicate(x, &lower));
  PetscCall(VecDuplicate(x, &upper));
  PetscCall(VecSet(lower, 0.));
  PetscCall(VecSet(upper, 1.));
  for (PetscInt i = 0; i < 8; ++i) {
    PetscCall(VecSetValue(x, i, values[i], INSERT_VALUES));
    PetscCall(VecSetValue(f, i, residuals[i], INSERT_VALUES));
  }
  PetscCall(VecAssemblyBegin(x));
  PetscCall(VecAssemblyEnd(x));
  PetscCall(VecAssemblyBegin(f));
  PetscCall(VecAssemblyEnd(f));
  PetscCall(SNESSetFunction(snes, f, identity, NULL));
  PetscCall(SNESVISetVariableBounds(snes, lower, upper));
  PetscCall(SNESVIGetActiveSetIS(snes, x, f, &active));
  PetscCall(SNESVIComputeInactiveSetFnorm(snes, f, x, &norm));
  PetscCall(ISGetSize(active, &count));
  PetscCall(ISGetIndices(active, &indices));
  PetscCall(PetscGetVersionNumber(&major, &minor, &subminor, &release));
  PetscCall(PetscPrintf(PETSC_COMM_SELF,
      "{\"version\":[%d,%d,%d],\"default_tolerance\":%.17g,"
      "\"configured_tolerance\":%.17g,\"inactive_norm\":%.17g,\"active\":[",
      (int)major, (int)minor, (int)subminor, (double)default_tolerance,
      (double)snes->vizerotolerance, (double)norm));
  for (PetscInt i = 0; i < count; ++i)
    PetscCall(PetscPrintf(PETSC_COMM_SELF, "%s%d", i ? "," : "", (int)indices[i]));
  PetscCall(PetscPrintf(PETSC_COMM_SELF, "]}\n"));
  PetscCall(ISRestoreIndices(active, &indices));
  PetscCall(ISDestroy(&active));
  PetscCall(VecDestroy(&x));
  PetscCall(VecDestroy(&f));
  PetscCall(VecDestroy(&lower));
  PetscCall(VecDestroy(&upper));
  PetscCall(SNESDestroy(&snes));
  PetscCall(PetscFinalize());
  return 0;
}
