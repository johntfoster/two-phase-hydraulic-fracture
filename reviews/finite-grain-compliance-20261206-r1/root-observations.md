# Root reproducibility observations

These observations apply to snapshot
91f8364755694f9d088bdf39553de7f1f853292a69d22312f7acd4944546fb20.
They do not alter the immutable payload or independent reports.

- ROOT-01, required: REPRODUCE.md names `confined_compliant_cell.py`, which
  does not exist. The provided entry point is `verify_confined_grain_cell.py`.
  Correct the reproduction instructions in a new snapshot and validate all
  named script paths before freezing it.
- ROOT-02, required: the exact `fosterBiotCoupling` revision is not supplied.
  Include the original reference source and provenance from accepted snapshot
  b73664875f80b0009849d6ac800b9b70bfbc968eeb242464cd314439832de810.
  The original manifest and snapshot identifier match; all four files in its
  `reference-source` directory match that immutable manifest. Source revision
  9e469c871ccf833287771e447b90761cc5c5ab03 is recorded in PROVENANCE.txt.

The scoped round cannot be declared accepted while these required
reproducibility corrections remain, regardless of its independent votes.
