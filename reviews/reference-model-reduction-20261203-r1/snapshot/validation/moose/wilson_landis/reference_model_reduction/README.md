# Damage extension of the finite-deformation reference

This is fresh evidence for the revised manuscript's reference-model extension.
The earlier `../finite_reduction/` scripts and their recorded results are
preserved as evidence for their earlier, different constitutive energy.

The new extension retains the source reference variables and material moduli:
F, J, bar J, phi_s0, W_s, W', W'', B, K, K_s and G. No independent
distension modulus is added. With damage zero, its energy is exactly the
reference neo-Hookean plus logarithmic distension/mineral energy at finite
F and bar J. The finite spectral split exactly partitions the source drained
energy and leaves pure compression undegraded. The logarithmic storage penalty
is modified with damage to give the Wilson–Landis coupling and storage Hessian.

Run from the root, using Python with NumPy, SciPy and SymPy:

```sh
python3 validation/moose/wilson_landis/reference_model_reduction/proof.py
python3 validation/moose/wilson_landis/reference_model_reduction/check.py
latexmk -lualatex -outdir=build main.tex
```

The symbolic check proves intact energy and mineral-law equivalence, the
finite reference Biot coefficient, damaged coupling/storage, leading pressure
potential and split partition identities. The numerical check independently
solves the logarithmic mineral equation before differentiating the resulting
pressure potential. It measures energy, stress, fluid content, damage force
and microstress against the Wilson–Landis limits, plus intact finite energy,
compression, frame indifference and the scalar-distension identity.
Generated evidence lives in `build/wilson-landis/reference-model-reduction/`.

The limit assumes F=I+eta grad u_hat, p=eta p_hat and
G_cs=eta^2 G_cs_hat, with fixed damage and reference damage gradient.
Current-solid-volume fracture weighting and its spatial gradient metric are
retained. The fully damaged state is a constrained intrinsic-volume limit,
not a state of finite intrinsic compressibility. This is a single-solid,
incompressible-water constitutive verification; it does not verify spatial
fracture propagation, a reacting two-solid generalization or the active
intrinsic Newtonian flow closure against Wilson–Landis flow.
