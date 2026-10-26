# Compressible four-phase fracture application

This application solves the documented one-dimensional plane-strain,
full-dynamic C=0 specialization for Models I and II. All four intrinsic
densities vary. The equation/object map and precise unsupported paths are in
[EQUATION_MAP.md](EQUATION_MAP.md).

Build against the shared verified prebuilt MOOSE checkout:

```bash
moose_app/build.sh
```

The default checkout is `.agent-runtime/moose`; the environment is Conda
`moose`. A repository-relative `MOOSE_FRAMEWORK_PATH` override is supported.
The build script never installs or rebuilds the shared framework. See
`references/notes/implementation-readiness.md` for the observed toolchain.

From the repository root, inside the `moose` environment:

```bash
moose_app/four_phase_fracture-opt -i validation/moose/homogeneous_model1.i \
  Outputs/file_base=.agent-runtime/homogeneous-model1
```

`homogeneous_model2.i` selects the common composition-dependent energy.
Both physical decks impose PETSc variational-inequality damage bounds
`d_old <= d <= 1`. The manufactured decks intentionally prescribe forced
interior damage and are verification problems, not physical loading recipes.

Reproduce the compiled checks with Python including NumPy and SciPy:

```bash
python3 validation/moose/generate_homogeneous.py
python3 validation/moose/generate_mms.py
python3 validation/moose/run_checks.py
python3 validation/moose/check_material_and_bounds.py
python3 validation/moose/package_evidence.py
```

The MMS generator also requires SymPy. The runners find `conda` on PATH,
falling back to the user's `miniconda3/bin/conda`, and invoke the `moose`
environment. Runtime outputs remain in the ignored `.agent-runtime` directory;
the packaging command preserves selected reproducibility evidence separately.

Original constitutive and kernel code is Apache-2.0. Imported generic MOOSE
application scaffolding retains its source notices; see root licensing records.
The preserved Talha source tree is not built or modified by this app.
