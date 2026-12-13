# Simulated AI scientific review: one-solid conservative specialization

Review the current one-solid/gas/water governing formulation, accepted finite
solid law, variational derivation, thermodynamic work identities, conservative
weak forms, intrinsic viscous flux test terms and EG source specialization.
Review notation, source fidelity and the scope of the current evidence claims.
The whole manuscript is supplied for context. Figures and results not yet
obtained must remain explicitly outstanding. This is not full-project final
acceptance and does not close GOAL item 9 or accept a one-solid app interface.

The constitutive checks reproduce from this snapshot using Python with NumPy,
SciPy and SymPy. Copy the read-only snapshot to a fresh ignored runtime path
before running commands that write outputs. Commands, in order:

    python3 validation/reference_model/reduction/proof.py
    python3 validation/reference_model/reduction/check.py
    python3 validation/reference_model/reduction/verify_two_fluid_power.py

The last script deliberately refuses an existing evidence filename. In a fresh
runtime COPY only, remove its copied output first or redirect the output path
in a separately recorded runner; do not change the immutable snapshot.
Build with latexmk -lualatex -outdir=build main.tex. The supplied small-opening
figure is a fixed-mesh, short-prefix observation, not propagation convergence.
The full running mechanical cases and old implementation suites are outside
this scoped review. The specialized interface and fresh coupled matrix-flow,
KGD and moving-opening verification remain required.

All material is private. Original PDF and parent source licenses/provenance
remain unchanged. No publication authorization is supplied.
