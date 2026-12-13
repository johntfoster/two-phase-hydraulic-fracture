"""Replay the qualified physical water input with a larger fluid receive workspace.

Require qualified small MPI2 balances and serial field/true-residual gates.
Reuse only a successful same-physics preparation, never the failed loading
trajectory. Permit variable declaration order and algebraic solver options
only; retain physical viscosities, compliance, geometry and nonlinear tolerances.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import mpi_case_runner
from prepared_schur_compliant_fracture import SPLIT


def variable_blocks(text):
    match = re.search(r'^\[Variables\]\n(.*?)^\[\]\n', text, re.M|re.S)
    assert match
    blocks = re.findall(r'^  \[[^\]]+\]\n.*?^  \[\]\n', match[1], re.M|re.S)
    assert ''.join(blocks) == match[1]
    return match, blocks


def scalar_last(text):
    match, blocks = variable_blocks(text)
    scalar = lambda block: bool(re.search(r'^    family = SCALAR$', block, re.M))
    assert sum(scalar(block) for block in blocks) == 1
    ordered = [block for block in blocks if not scalar(block)]+[block for block in blocks if scalar(block)]
    return text[:match.start(1)]+''.join(ordered)+text[match.end(1):]


def canonical_variables(text):
    match, blocks = variable_blocks(text)
    return text[:match.start(1)]+''.join(sorted(blocks))+text[match.end(1):]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--name', required=True)
    parser.add_argument('--ranks', type=int, default=4)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source_path = evidence/(args.source+'.json')
    source = json.loads(source_path.read_text())
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert source['all_ranks_library_verified'] and source['exit_code'] is not None
    for path, digest in source['bindings'].items():
        assert sha(path) == digest, path
    params = copy.deepcopy(source['parameters'])
    assert params['gas'] == 0 and not params['matched']
    assert params['grain_compliance_choice'] == 'physical'
    assert params['beta_s'] == 1/params['material']['K_s']
    prep_path = evidence/(params['prepared_from']+'.json')
    prep = json.loads(prep_path.read_text())
    assert prep['exit_code'] == 0 and prep['all_ranks_library_verified']
    assert prep['parameters']['stage'] == 'mechanical_preparation'
    assert prep['parameters']['material'] == params['material']
    for path, digest in prep['bindings'].items():
        assert sha(path) == digest, path
    manifest_path = Path('.agent-runtime/vi-field-split-cohort-r3/source-manifest-r1.json')
    manifest = json.loads(manifest_path.read_text())
    old_root = Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app')
    app_root = manifest_path.parent/'moose_app'
    for path, digest in manifest['frozen_source_sha256'].items():
        assert sha(path) == sha(app_root/Path(path).relative_to(old_root)) == digest, path
    for path, digest in manifest['added_files'].items():
        assert sha(path) == digest, path
    assert source['library_sha256'] == prep['library_sha256'] == manifest['frozen_library_sha256']
    app = app_root/'four_phase_fracture-opt'
    library = app_root/'lib/libfour_phase_fracture-opt.so.0'
    gates = {}
    for name in ['vi-true-water-small-controls-r1', 'vi-true-gas-water-small-controls-r4']:
        path = evidence/(name+'-execution.json')
        gate = json.loads(path.read_text())
        assert gate['passed'] and gate['library_sha256'] == sha(library)
        for bound, digest in gate['bindings'].items():
            assert sha(bound) == digest, bound
        gates[name] = dict(receipt=str(path), sha256=sha(path))
    new_gates = [
        Path('provenance/solid-fluid-a11-small-water-qualification-20261207-r1.json'),
        evidence/'solid-fluid-a11-water-n24-serial-field-control-r1.json',
        evidence/'solid-fluid-a11-water-n24-serial-true-residuals-r1.json',
    ]
    for path in new_gates:
        gate = json.loads(path.read_text())
        assert gate['passed']
        for bound, digest in gate['bindings'].items():
            assert sha(bound) == digest, bound
        gates[str(path)] = dict(receipt=str(path), sha256=sha(path))
    for name in ['solid-fluid-a11-water-n24-mpi2-r1', 'solid-fluid-a11-water-n24-mpi1-r1']:
        check = json.loads((evidence/(name+'.json')).read_text())
        assert check['exit_code'] == 0 and check['all_ranks_library_verified']
        assert check['library_sha256'] == sha(library)
    original = Path('.agent-runtime/reference-model')/args.source/'flow.i'
    assert sha(original) == source['input_sha256']
    text = original.read_text()
    assert '[Preconditioning]' not in text
    names = "  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
    values = "  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
    monitor = "  petsc_options = '-snes_linesearch_monitor'"
    assert text.count(names) == text.count(values) == text.count(monitor) == 1
    text = text.replace(names, "  petsc_options_iname = '-snes_type -ksp_type -ksp_rtol -ksp_atol -ksp_max_it -ksp_gmres_restart -ksp_norm_type -ksp_pc_side -ksp_gmres_cgs_refinement_type'")
    text = text.replace(values, "  petsc_options_value = 'vinewtonrsls fgmres 1e-11 1e-16 1000 10 unpreconditioned right refine_always'")
    text = text.replace(monitor, monitor[:-1]+" -ksp_monitor_true_residual -ksp_converged_reason -ksp_error_if_not_converged'")
    split = SPLIT.replace('    type = FSP\n', '    type = VIReducedFieldSplitPreconditioner\n    enforce_true_linear_residual = true\n')
    for old, new in [
        ("splitting = 'mechanical pressure'", "splitting = 'solid fluid'"),
        ('    [mechanical]\n', '    [solid]\n'),
        ('    [pressure]\n', '    [fluid]\n'),
        ("vars = 'ux uy vwx vwy d'", "vars = 'ux uy d'"),
        ("vars = 'pw pressure_cell pressure_gauge'", "vars = 'vwx vwy pw pressure_cell pressure_gauge'"),
    ]:
        assert split.count(old) == 1, old
        split = split.replace(old, new)
    assert split.count("petsc_options_value = 'full selfp'") == 1
    split = split.replace("petsc_options_value = 'full selfp'", "petsc_options_value = 'full a11'")
    qualified = Path('.agent-runtime/reference-model/solid-fluid-a11-water-n24-mpi2-r1/flow.i').read_text()
    assert split.strip() == qualified[qualified.index('[Preconditioning]\n'):].strip()
    text = scalar_last(text)
    split = split.replace(" -mat_mumps_icntl_23'", " -mat_mumps_icntl_23 -mat_mumps_icntl_4'")
    split = split.replace(" mumps 100 2048'", " mumps 100 2048 2'")
    fluid_start = split.index('    [fluid]\n')
    fluid = split[fluid_start:]
    assert fluid.count("mumps 100 2048 2'") == 1
    split = split[:fluid_start]+fluid.replace("mumps 100 2048 2'", "mumps 100 4096 2'")
    # The preceding fluid4 factorization reported a 20,766,464-byte receive need.
    # Its 100-percent workspace supplied 1,997,460 bytes. A 2400-percent
    # workspace predicts about 25 MB; the separate 4096 MB cap stays fixed.
    fluid_start = split.index('    [fluid]\n')
    fluid = split[fluid_start:]
    assert fluid.count("mumps 100 4096 2'") == 1
    split = split[:fluid_start]+fluid.replace("mumps 100 4096 2'", "mumps 2400 4096 2'")
    text += split
    normalize = lambda value: canonical_variables(re.sub(r'^  petsc_options(?:_iname|_value)? = .*\n', '', value, flags=re.M))
    assert normalize(text.removesuffix(split)) == normalize(original.read_text())
    runtime = Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'
    deck.write_text(text)
    previous_grain = Path(params['grain_compliance_manifest'])
    grain = json.loads(previous_grain.read_text())
    assert grain['choice'] == 'physical' and grain['beta_s'] == params['beta_s']
    grain.update(material_library_sha256=sha(library),
                 source_manifest=str(manifest_path),
                 source_manifest_sha256=sha(manifest_path),
                 original_manifest=str(previous_grain), original_manifest_sha256=sha(previous_grain))
    current_grain = runtime/'grain-compliance-manifest.json'
    current_grain.write_text(json.dumps(grain, indent=2)+'\n')
    params.update(name=args.name, app=str(app), mpi_entrypoint_source=str(Path(__file__).resolve()),
                  mpi_entrypoint_sha256=sha(__file__), grain_compliance_manifest=str(current_grain),
                  grain_compliance_manifest_sha256=sha(current_grain),
                  input_only_reference_case=args.source, input_only_reference_exit_code=source['exit_code'],
                  source_trajectory_adopted=False, physical_sources_byte_identical=True,
                  qualified_small_solver_gates=gates, solver_cohort_manifest=str(manifest_path),
                  solver_cohort_manifest_sha256=sha(manifest_path),
                  cross_library_preparation_reuse='same physical source; original successful preparation retained',
                  ksp_rtol=1e-11, ksp_atol=1e-16, krylov_restart=10,
                  enforce_true_linear_residual=True, scalar_constraints_declared_last=True,
                  solver_blocks=['solid_damage', 'fluid_velocity_and_EG_pressure'],
                  block_composition='flat full/a11 Schur',
                  Schur_preconditioner='assembled fluid block a11', explicit_selfp_product=False,
                  linear_solver='FGMRES full/A11 Schur with true residual, block MUMPS',
                  mumps_block_caps_MB={'solid_damage':2048, 'fluid':4096},
                  mumps_block_workspace_percent={'solid_damage':100, 'fluid':2400},
                  preceding_receive_buffer_failure='physical-water-normal8-solid-fluid-a11-fluid4-r1',
                  mumps_block_verbosity=2, physical_equations_and_nonlinear_tolerances_changed=False,
                  refined_solver_and_opening_qualified=False)
    control = dict(scope=__doc__, passed_input_control=True, parameters=params,
                   source=str(source_path), source_sha256=sha(source_path),
                   successful_preparation=str(prep_path), successful_preparation_sha256=sha(prep_path),
                   deck_sha256=sha(deck), only_variable_order_and_solver_options_changed=True,
                   canonical_physical_input_identical=True)
    (runtime/'input-control.json').write_text(json.dumps(control, indent=2)+'\n')
    mpi_case_runner.RANKS = args.ranks
    mpi_case_runner.run(app, deck, Path('build/reference-model')/args.name, runtime, args.name, params)


if __name__ == '__main__':
    main()
