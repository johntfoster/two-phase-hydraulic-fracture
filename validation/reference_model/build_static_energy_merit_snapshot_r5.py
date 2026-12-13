"""Build the numerical energy-search prototype in a separate maintained-source copy.

Preserve every mapped source library and the framework. Compilation does not
qualify the merit gradient, static initializer or physical opening.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, required=True)
    parser.add_argument('--wall-seconds', type=int, default=600)
    args = parser.parse_args()
    assert args.wall_seconds > 0 and '/' not in args.name
    root = Path.cwd()
    cohort = root/'.agent-runtime'/args.name
    assert not cohort.exists()
    available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                         if line.startswith('MemAvailable:')))*1024
    assert available > 8*1024**3
    source = root/'.agent-runtime/maintained-pressure-work-source-r1/moose_app'
    target = cohort/'moose_app'
    files = [source/'Makefile']
    files += [p for part in ['src', 'include'] for p in (source/part).rglob('*')
              if p.is_file() and p.suffix in ('.C', '.h')]
    hashes = {str(p): sha(p) for p in files}
    for path in files:
        copy = target/path.relative_to(source)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, copy)
        assert sha(copy) == hashes[str(path)]
    prototype = root/'validation/prototypes/static_energy_merit_r5'
    additions = {}
    for name, category in [('ADStaticInitializationMerit','materials'),('StaticEnergyLineSearch','userobjects')]:
        for folder, suffix in [('include','.h'),('src','.C')]:
            old = prototype/folder/(name+suffix)
            new = target/folder/category/old.name
            new.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(old,new)
            additions[str(old)] = dict(target=str(new),sha256=sha(old))
    plan = root/'validation/evidence/reference-model/static-energy-merit-prototype-r4-plan.json'
    planned = json.loads(plan.read_text())
    assert all(sha(p)==h for p,h in planned['bindings'].items())
    base_plan = root/'validation/evidence/reference-model/static-energy-merit-prototype-r3-plan.json'
    base = json.loads(base_plan.read_text())
    # The historical plan also binds an earlier manuscript. Require exact
    # compiled material sources and the still-protected base library here.
    physical = json.loads((root/'.agent-runtime/static-energy-merit-source-r4/source-manifest.json').read_text())
    assert all(sha(p)==h for p,h in physical['maintained_source_files'].items())
    assert sha(source/'lib/libfour_phase_fracture-opt.so.0')==base['base_library_sha256']
    framework = root/'.agent-runtime/moose'
    protected = [source/'four_phase_fracture-opt', source/'lib/libfour_phase_fracture-opt.so.0',
                 root/'moose_app/lib/libfour_phase_fracture-opt.so.0',
                 framework/'framework/libmoose-opt.so.0']
    for name in ['damaged-grain-compliance-cohort-r1', 'solid-following-fluid-boundary-cohort-r1',
                 'lee-wheeler-extrapolated-momentum-cohort-r2']:
        protected.append(root/'.agent-runtime'/name/'moose_app/lib/libfour_phase_fracture-opt.so.0')
    protected += [root/'.agent-runtime/maintained-boundary-source-build-r1/moose_app/lib/libfour_phase_fracture-opt.so.0',
                  root/'.agent-runtime/intrinsic-pressure-gradient-cohort-r1/moose_app/lib/libfour_phase_fracture-opt.so.0']
    protected += [root/'.agent-runtime/static-energy-merit-source-r3/moose_app/lib/libfour_phase_fracture-opt.so.0',
                  root/'.agent-runtime/static-energy-merit-source-r3/moose_app/four_phase_fracture-opt']
    protected += [root/'.agent-runtime/static-energy-merit-source-r4/moose_app/lib/libfour_phase_fracture-opt.so.0',
                  root/'.agent-runtime/static-energy-direction-probe-source-r2/moose_app/lib/libfour_phase_fracture-opt.so.0']
    before = {str(path): sha(path) for path in protected}
    manifest = cohort/'source-manifest.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, maintained_source_files=hashes,
        all_source_bindings={str(Path(p).relative_to(source)): h for p,h in hashes.items()},
        snapshot_files={str(target/Path(p).relative_to(source)): h for p,h in hashes.items()},
        prototype_additions=additions,
        protected_before=before), indent=2)+'\n')
    command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh', 'run', '--',
               '/usr/bin/timeout', '--kill-after=10', str(args.wall_seconds),
               'make', '-C', str(target), '-j1', 'BUILD_TEST_OBJECTS_LIB=no', 'MOOSE_DIR='+str(framework)]
    for name in ['framework/libmoose-opt.la', 'framework/contrib/pcre/libpcre-opt.la',
                 'framework/contrib/hit/libhit-opt.la', 'modules/module_loader/lib/libmodule_loader_with-opt.la',
                 'framework/include/base/MooseRevision.h', 'framework/include/base/MooseConfig.h']:
        command += ['-o', str(framework/name)]
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)
    started = time.time()
    with (cohort/'build.log').open('x') as log:
        child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        handle = dict(pid=child.pid,
            birth_ticks=int(Path('/proc', str(child.pid), 'stat').read_text().rsplit(')',1)[1].split()[19]),
            command=command, cpu=args.cpu)
        (cohort/'build-handle.json').write_text(json.dumps(handle, indent=2)+'\n')
        code = child.wait()
    unchanged = all(sha(p)==h for p,h in hashes.items()) and all(sha(p)==r['sha256'] for p,r in additions.items())
    snapshot_exact = all(sha(target/Path(p).relative_to(source))==h for p,h in hashes.items()) and all(sha(r['target'])==r['sha256'] for r in additions.values())
    external_unchanged = all(sha(p)==h for p,h in before.items())
    library = target/'lib/libfour_phase_fracture-opt.so.0'
    paths = [Path(__file__), plan, base_plan, prototype/'TRACEABILITY.md', *map(Path,additions), manifest, cohort/'build.log', cohort/'build-handle.json']
    if library.exists():
        paths += [library, target/'four_phase_fracture-opt']
    result = dict(scope=__doc__, passed=code==0 and unchanged and snapshot_exact and external_unchanged,
        compiled=code==0, exit_code=code, elapsed_seconds=time.time()-started,
        maintained_source_unchanged=unchanged, snapshot_exact=snapshot_exact,
        protected_libraries_and_executable_unchanged=external_unchanged,
        app=str(target/'four_phase_fracture-opt'), library_sha256=sha(library) if library.exists() else None,
        merit_and_gradient_controls_passed=False, static_initialization_qualified=False, physical_fracture_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output = root/'validation/evidence/reference-model'/(args.name+'-build-r1.json')
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], flush=True)
    assert result['passed']


if __name__ == '__main__':
    main()
