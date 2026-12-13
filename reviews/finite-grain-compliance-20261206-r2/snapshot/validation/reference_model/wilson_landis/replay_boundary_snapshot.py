"""Replay a manifest-bound boundary input without reading live mesh or app bytes."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--mesh', type=Path, required=True)
    parser.add_argument('--app', type=Path, default=Path('.agent-runtime/loaded-exterior-cohort-r1/moose_app/four_phase_fracture-opt'))
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    snapshot = args.snapshot.resolve()
    manifest_path = snapshot.parent / 'manifest.json'
    identifier = sha(manifest_path)
    assert identifier == (snapshot.parent / 'snapshot-id.txt').read_text().strip()
    manifest = json.loads(manifest_path.read_text())
    for name, expected in manifest.items():
        assert sha(snapshot / name) == expected, name

    def bound(relative):
        path = (snapshot / relative).resolve()
        assert str(path.relative_to(snapshot)) in manifest, relative
        return path

    deck, mesh, app_source = (bound(p) for p in [args.input, args.mesh, args.app])
    library_source = bound(args.app.parent / 'lib/libfour_phase_fracture-opt.so.0')
    resources = snapshot / 'share/moose/data'
    assert resources.is_dir()
    work = args.work.resolve()
    assert work != snapshot and snapshot not in work.parents
    assert not work.exists(), 'Use a fresh replay work directory'
    work.mkdir(parents=True)
    app = work / 'moose_app/four_phase_fracture-opt'
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    library.parent.mkdir(parents=True)
    shutil.copy2(app_source, app)
    shutil.copy2(library_source, library)
    app.chmod(0o555)
    (work / 'share/moose').mkdir(parents=True)
    (work / 'share/moose/data').symlink_to(resources, target_is_directory=True)
    # Keep preloading local to this process; parsed-material JIT spawns a shell.
    shim_source = work / 'process_local_preload.c'
    shim = work / 'process_local_preload.so'
    shim_source.write_text('#include <stdlib.h>\n'
                          '__attribute__((constructor)) static void clear_loader_environment(void) {\n'
                          '  unsetenv("LD_PRELOAD"); unsetenv("LD_DEBUG");\n}\n')
    compiler = shutil.which('cc')
    assert compiler, 'A C compiler is required for process-local loader setup'
    shim_command = [compiler, '-shared', '-fPIC', '-O2', str(shim_source), '-o', str(shim)]
    subprocess.run(shim_command, check=True)
    log = work / 'replay.log'
    command = [str(app), '--n-threads=1', '-i', str(deck),
               'Mesh/disk/file=' + str(mesh), 'Outputs/file_base=' + str(work / 'result')]
    env = dict(os.environ, LD_PRELOAD=str(shim)+':'+str(library), LD_DEBUG='libs', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    with log.open('w') as stream:
        result = subprocess.run(command, cwd=work, env=env, stdout=stream, stderr=subprocess.STDOUT)
    loaded = bool(re.search(r'calling init:\s*' + re.escape(str(library)), log.read_text()))
    assert sha(app) == sha(app_source) and sha(library) == sha(library_source)
    receipt = dict(snapshot=identifier, manifest_files_verified=len(manifest), command=command,
                   input=str(deck.relative_to(snapshot)), mesh=str(mesh.relative_to(snapshot)),
                   app_sha256=sha(app), library_sha256=sha(library),
                   process_local_loader_setup=dict(source_sha256=sha(shim_source), library_sha256=sha(shim),
                                                   command=shim_command, compiler_version=subprocess.check_output([compiler, '--version'], text=True).splitlines()[0]),
                   copied_library_initialization_verified=loaded, exit_code=result.returncode,
                   log_sha256=sha(log), replay_driver_sha256=sha(Path(__file__)))
    (work / 'replay.json').write_text(json.dumps(receipt, indent=2) + '\n')
    assert result.returncode == 0 and loaded, receipt
    print(work / 'replay.json', flush=True)


if __name__ == '__main__':
    main()
