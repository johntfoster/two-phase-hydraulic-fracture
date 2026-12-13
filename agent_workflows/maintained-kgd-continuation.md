# Prepared handoff to the maintained application

The current fine producer remains F79 through normalized volume0.07002.
Do not interrupt it or launch a duplicate of its advance. The next intended
window is0.07002 to0.09002 on its two existing rank partitions, using the
maintained application and the guarded unused-gradient option.

The new drivers are input/recovery controls, not new constitutive objects:

- `verify_canonical_native_source.py` checks a source-specific native
  checkpoint and freshly exports its actual decoded endpoint. Its plan-only
  mode is explicitly not a passed compatibility test.
- `continue_canonical_verified_kgd.py` requires that exact source's successful
  decoded-state record and checks every checkpoint path and byte before
  recovery. It retains the original `IterationAdaptiveDT` type, finite
  material, published correction and nonlinear/physical tolerances.

`KGD-maintained-continuation-preflight-r1.json` in the reference-model evidence
directory records completed input tests using the qualified0.05002 source.
Both generated inputs pass real MOOSE syntax checks. The continuation input
differs only in endpoint, initial dt within the original timestepper, and the
guarded unused-gradient settings. A wrong-kind compatibility record is
rejected before new input/output creation. No physical advance was launched
by these controls.

After the0.07002 owner has completed all six physical audits and its initial
transfer check, run a new source-specific readback:

```sh
python validation/reference_model/wilson_landis/verify_canonical_native_source.py \
  KGD-fine-profile-growth-t0p07002-r1 \
  --name KGD-fine-through0p07002-maintained-native-r1 --disabled-only
```

Require its successful fresh endpoint comparison. Then prepare and inspect
the next input with `--input-only` and a distinct input-control name before
executing this continuation:

```sh
python validation/reference_model/wilson_landis/continue_canonical_verified_kgd.py \
  KGD-fine-profile-growth-t0p07002-r1 \
  --audit-summary KGD-fine-profile-growth-t0p07002-r1-constraint-audits-r3-execution \
  --name KGD-fine-maintained-profile-growth-t0p09002-r1 \
  --comparison-end 0.09002 --comparison-step 0.02 --comparison-step-cap 0.02 \
  --cpus 2 3 --optimal-iterations 80 --iteration-window 16 \
  --nonlinear-iteration-budget 80 --wall-limit-seconds 14400 \
  --stop-on-first-solve-failure \
  --native-bridge KGD-fine-through0p07002-maintained-native-r1
```

Use the verified MOOSE environment. Start no advance if the source owner,
readback or input checks fail. After execution, require the exact inherited
history, requested endpoint, actual rank libraries, all six original physical
audits and initial transfer check. Keep failed runs. Subsequent same-library
windows may use the existing iteration-budget driver after this handoff is
qualified; this cross-library driver permits only its specified library pair.

This preparation supplies no new trajectory, KGD agreement, general speedup
or physical-opening range. Retain fraction gradients whenever intrinsic shear
or another active consumer requires them. Physical opening studies retain
physical grain compliance and phase viscosities.
