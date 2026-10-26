# Private scientific source supplement

This packet contains the manuscript, exact controlling parent TeX, original
new implementation, Python reference/checkers, numerical inputs, raw compiled
outputs, and digest-bound evidence for the reported branch. It is an internal
delivery, not a public release of the parent or Talha's private repository.
The complete upstream import remains preserved in the working repository;
the computational supplement does not need to build that legacy application.

## Integrity and layout

`MANIFEST.json` maps every payload path to SHA-256. `SNAPSHOT_ID` is the
SHA-256 of that manifest. These two metadata files are self-excluded.
Verify all listed hashes before use. Make a writable extraction for execution;
the review copy is immutable. Historical derivation notes are included because
the numerical evidence identifies those exact bytes as derivation inputs.
The governing candidate is `main.tex` and its included `sections/`, not a
preparatory note's old progress statement. Scientific review reports are
delivered separately and are not inputs to the computations.

## Python and manuscript reproduction

From the writable extraction root:

```bash
python3 -m venv .agent-runtime/python
.agent-runtime/python/bin/pip install -r validation/requirements-local-checks.txt
.agent-runtime/python/bin/python validation/check_full_constitutive.py > .agent-runtime/constitutive-replay.json
.agent-runtime/python/bin/python validation/homogeneous_reference.py --output .agent-runtime/homogeneous-replay.json
latexmk -lualatex -outdir=build main.tex
```

The full constitutive checker should reproduce its complete 204 check records
and scientific input hashes. Git revision, timestamp, working path and runtime
metadata may differ. The homogeneous reference should reproduce its state
endpoints, energy/mass defects within roundoff, and first-order time refinement.
Recorded canonical evidence is not overwritten by these commands. The shipped
figure was generated from its recorded JSON by `validation/plot_homogeneous.py`.
The LaTeX build requires LuaLaTeX, BibTeX, latexmk and the packages named in
`main.tex`; the recorded build used TeX Live 2022/Debian.

## Compiled MOOSE reproduction

The source supplement is self-contained for the application, not a vendored
MOOSE/compiler distribution. The exact external framework commit is in `validation/moose/evidence/implementation-binding.json`; observed
toolchain versions are in `validation/moose/evidence/toolchain.log`.
The pre-existing framework premake-check change is disclosed in
`framework-local.patch` beside that record. It changes the build precheck,
not a governing application operator. Fresh-framework and arbitrary-platform
builds are not claimed by the recorded evidence.

The pinned setup helper is shipped under
`.agent/shared/skills/setup-moose-conda/`. It expects a consumer Git root and
Conda environment `moose`. For a standalone archive, initialize its writable
root with `git init` before using the helper. Make
`.agent-runtime/moose` a link to the required prebuilt framework on your host,
or supply a repository-relative `MOOSE_FRAMEWORK_PATH`. Do not modify a shared
framework just to build the application. Then use:

```bash
moose_app/build.sh
python3 validation/moose/run_checks.py
python3 validation/moose/check_material_and_bounds.py
```

The runners use the installed Conda `moose` environment and write transient
logs/CSVs under `.agent-runtime/implementation-readiness`. They also write new
summary JSONs in the writable extraction; compare them against the untouched
immutable packet. The exact input decks are already shipped. Regenerating the
MMS decks requires SymPy; the generators and their expressions are included.
`package_evidence.py` is the coordinator's evidence-capture tool and expects
the original toolchain audit layout; it is not needed to solve or compare the
shipped problems.

## Claimed scope

The three-dimensional constitutive formulas have derivative checks at
nondiagonal finite deformations. The compiled PDE application is one-dimensional
plane strain with full phase dynamics, smooth positive active phases, the C=0
elastic witness, and the stated Model I/II shared damage field. It does not
claim multidimensional crack propagation, phase appearance, shock stability,
general reservoir boundaries, an unforced nonuniform discrete-energy theorem,
or physical calibration. The verification matrix separates those categories.

Original new code uses Apache-2.0, and original new manuscript text uses
CC-BY-4.0; license texts are included. Third-party and parent source notices
and rights remain unchanged.
