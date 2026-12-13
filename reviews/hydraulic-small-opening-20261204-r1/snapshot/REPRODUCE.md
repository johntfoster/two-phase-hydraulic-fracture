# Reproduction order and dependencies

This private supplement contains the manuscript, code, actual input/output
bindings, data, licenses and original source PDFs for this scoped increment.
It is not a public release. Use a fresh writable copy or checkout for runs;
do not write into this read-only scientific snapshot or overwrite receipts.

The compiled runs use application library SHA256
207202fcdf5585252d9ceb2256eec2545a47d1768ea69fd419ce086a98e06903,
MOOSE abafb58b67a6, moose-dev 2026.02.20, libMesh 1.9.0-pre,
PETSc 3.24.4 and the verified conda moose environment. Python uses NumPy,
SciPy, SymPy, netCDF4 and Matplotlib. LuaLaTeX/latexmk build main.tex.
MOOSE/framework/conda are external pinned build dependencies, not vendored
into this supplement. Configure the installed MOOSE data path when relocating
the executable. The repository env helper supplies the recorded toolchain.

1. Run verify_hydraulic_scaling.py with a fresh --name.
2. Run circular_kgd.py with fresh --name, --opening-scale ETA, tight nonlinear
   tolerances 1e-12/1e-11, dt=1e-5 and end=2e-5 (comparison times). The
   reference case eta=1 is an already verified completed run. Each other
   eta independently prepares zero-pressure displacement and Q1 damage.
3. Run verify_circular_kgd_mass.py, verify_circular_kgd_work.py and
   verify_circular_kgd_admissibility.py on each fresh completed case. Their
   normalized gates remain 3e-8 per mass row and 2e-6 relative work.
4. Run compare_hydraulic_scaling.py on the six recorded or reproduced cases,
   then plot_hydraulic_scaling.py with fresh output names. Total pressure
   includes both CG and P0 parts. The pressure comparison uses cell corner
   traces; displacement increments and relative flux use saved Q2 samples.
5. latexmk -lualatex -outdir=build main.tex. The retained PDF/images show the
   built manuscript and inspected figure/equation layout.

The original eta=1 long executions are failures. The admissibility auditor's
explicit --accepted-prefix-of-failed-run diagnoses their saved accepted
states without changing the exit code or claiming completed time histories.
Longer eta=.01 execution is deliberately excluded from accepted evidence
because its execution and full audits are still pending.
