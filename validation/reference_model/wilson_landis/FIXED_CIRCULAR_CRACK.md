# Fixed-crack circular mechanical checks

`circular_fixed_crack.py` uses the sole finite constituent material and the
accepted C6 circular exterior. It prescribes uniform water pressure and a
fixed diffuse damage profile, with one solid and one incompressible fluid.
This mechanical check solves quadratic displacement and global boundary
amplitudes. Pressure and damage are given fields; no phase-mass equation,
saturation transport or damage evolution is solved here. Production flow
retains the centered EG/entropy-viscosity method.

The material has reference-mixture G = 0.375, K = 0.625, K_s = K/0.55,
initial solid fraction 0.9 and B0 = 0.45. Solid B and gas are absent fixed
reductions. The intrinsic toughness is 0.9375e-6/0.9, with length 2 and
degradation shape 1.01. This preserves the reference-volume normalization
of the active constituent energy. The exterior G/K/B come from the explicit
parent phase-volume weights, through `exterior_phase_properties.py`.
These are verification choices; the Figure 5 passage does not specify all
of these source material and remote-loading data.

The horizontal crack half-length is 5. Damage is the nodal linear
interpolation of exp(-distance/2), where distance is measured from the line
segment. The rectangular fine patch extends to x = 9 and y = 4. A conforming
graded QUAD9 ring joins it to the reference circle. Changing circle radius
also stretches that ring; changing core spacing changes its angular geometry.
The geometry verifier checks conformity, boundary coverage, sampled positive
Jacobians and radius/area errors. The h = 1 case fails the unchanged 1e-4
relative-radius target. The h = 0.5 and 0.2 meshes pass. Failed driver/gate
attempts remain in their original runtime directories; the durable successful
geometry receipt is `rectangular-circular-geometry-r4.json`.

Two exterior loading choices are explicit. `zero-total-stress` prescribes
zero remote total stress with the same pressure as the interior. Its affine
far field expands. `zero-far-strain` prescribes remote total stress -B0*p
on both axes, giving zero affine strain. Neither choice is inferred from an
unspecified source parameter. Both use the loaded conservative boundary
functional, actual reference normal and polar moment measure.

Run in the verified MOOSE environment, with fresh names:

```sh
python3 validation/reference_model/wilson_landis/circular_fixed_crack.py --name LOCAL_CIRCULAR --spacing .5 --radius 30 --modes 4
python3 validation/reference_model/wilson_landis/verify_circular_fixed_crack.py LOCAL_CIRCULAR --name LOCAL_CIRCULAR_WORK
python3 validation/reference_model/wilson_landis/diagnose_fixed_crack_kinematics.py LOCAL_CIRCULAR --name LOCAL_CIRCULAR_KINEMATICS
```

The independent audit reconstructs Q2 displacement and the Q1 damage gradient
on the actual geometry. It differences the scalar pressure-transform potential
at fixed damage and fixed reference damage gradient. This includes deformation
of the spatial crack gradient. It separately checks modal moments, loaded
boundary work, reference energy, current volume and sampled admissibility.
Its work, energy and volume tolerances are respectively 2e-6, 2e-9 and 2e-12
relative; the modal tolerance is 2e-10 absolute. These checks do not certify
fluid transport, phase-mass conservation or crack growth.

Six completed cases compare 2/4/8 modes at radius 30 and h = 0.5, radius 60
at four modes, h = 0.2 at eight modes, and zero far-field strain at radius 30
and h = 0.5. Every case passes the independent work/state audit. The reported
probe is u_y(0,2), rather than a displacement jump at the centerline.

| Control | Relative probe change |
| --- | ---: |
| 2 to 4 modes | -8.11e-7% |
| 4 to 8 modes | below 1e-9% |
| Radius 30 to 60 | -0.00184% |
| h = 0.5 to 0.2 | +25.02% |
| Zero total stress to zero far-field strain | -49.70% |

The labeled artifact and bound receipt are
`circular-fixed-crack-boundary-mesh-controls-r2.pdf` and the corresponding
JSON. The original plot layout is preserved as R1; R2 changes formatting only.
Kinematic reconstruction gives maximum sampled displacement-gradient norms
0.00265 and 0.00808 on h = 0.5 and 0.2. This diagnoses finite strain locally;
it does not replace a controlled small-opening limit. The h = 0.1 refinement initially stopped at the 16-iteration cap. A retry
with the same equations, load and tolerances converged in 27 iterations
after increasing that cap to 80. Its independent work/state audit passes.
The last probe change is +10.98%, and the maximum sampled displacement-gradient
norm is 0.01790. The labeled three-mesh result is
`circular-fixed-crack-three-mesh-controls-r1.pdf`; spatial accuracy remains open.

The dominant observed changes concern the mesh and prescribed exterior data.
The small radius/mode changes apply only to this fixed profile, load and probe.
There is no established spatial convergence, propagation threshold, exact
source loading or Wilson–Landis figure agreement. Source-matched damage
evolution and further limits remain required before Figure 5 adoption.
