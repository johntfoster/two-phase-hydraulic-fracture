# Named observables after native continuation

Some native continuations append numeric CSV rows without writing a header.
The original execution reader then interprets the first data row as field names.
Keep those original receipts and files unchanged. Do not use their `history`
dictionaries for pressure/injection curves.

Use `validation/reference_model/wilson_landis/recover_named_observable_history.py`
with a closed, successfully executed case and a fresh `--name`. It verifies the
execution bindings and reads each global observable by its Exodus name. Every
available CSV row must match a distinct saved time and every column must agree
with the named data. Headered CSV files are matched by name; headerless files
must pass the full value comparison in the Exodus column order. Missing columns,
swapped unequal columns, repeated times and changed values are negative controls.

The generated CSV contains all saved Exodus states, including inherited frames.
Distinguish those frames from the continuation's newly executed states using
`native_recovery_inherited_frames` in the bound run parameters. For
`WL-viscosity-adaptive-target12-prefix-r1`, there are31 inherited and42 new states;
the original CSV covers only the latter. The recovered table has73 states.
The original headered31-state source also passes the comparison.

The inlet pressure is the sum of the named continuous and enrichment point
values at the reference origin, divided by the recorded opening scale. Comparison
time and total injected volume use the recorded time scale and full injection
rate. The upper displacement probe remains a fixed-reference-height observable.
It does not identify a physical crack surface or aperture.

These checks establish reporting consistency. Require the independent full-history
damage, domain, mass and work gates before adopting curves or continuing an
audited trajectory. Extract KGD profiles separately with the qualified graded-core
reader and report unavailable target lengths explicitly.
