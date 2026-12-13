# Private reproduction supplement

Use a fresh writable COPY for any commands producing files. Immutable inputs,
material sources, independent readers, evidence and selected outputs are
provided. The complete manuscript PDF/figure inputs are supplied for context.
MOOSE/conda/framework are pinned external dependencies, not a public release.
Use setup-moose-conda via the project toolchain for application commands.
Application library: f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5.
MOOSE abafb58b67a6; moose-dev2026.02.20; libMesh1.9.0-pre; PETSc3.24.4.
Python requires NumPy, SciPy, SymPy, mpmath, netCDF4 and Matplotlib.

Inspect the recorded commands/parameters in the scoped receipts before replay.
Run verify_damaged_grain_material.py, verify_damaged_grain_jacobian.py,
verify_damaged_grain_storage.py, verify_damaged_grain_limits.py,
verify_confined_grain_cell.py (including its independent reanalysis mode), then separately
prepared water/gas-water beta0/physical paired controls. All entrypoints are
under validation/reference_model; consult their --help in the writable copy
and agent_workflows/compliant-crack-comparisons.md for command ordering.
Use fresh output names; never remove copied failure evidence to obtain a pass.
The explicit essential-test work lift and fluid mass/energy remainders must
remain in the short coupled audits. Read material properties and units from
the actual bound inputs; there is no general conditioning-improvement claim.
Build manuscript with latexmk -lualatex -outdir=build main.tex.
