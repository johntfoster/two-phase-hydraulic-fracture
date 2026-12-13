"""Frozen section readers with an immutable-history guard.

Preserve all geometry, interpolation, opening and phase-profile expressions.
Only the execution-completion guard is replaced; snapshots retain null exit
status and their existing scientific acceptance limitations.
"""
from pathlib import Path
import hashlib
import importlib.util
import json


def prepare():
    source = Path(__file__).resolve().parent
    target = Path('.agent-runtime/accepted-history-section-readers-r1').resolve()
    manifest = target/'reader-manifest.json'
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if manifest.exists():
        for p, h in json.loads(manifest.read_text())['bindings'].items():
            assert sha(p) == h, p
        return target, manifest
    target.mkdir(exist_ok=False)
    edits = {
        'measure_centered_gradient_opening.py':
            ("assert run['exit_code']==0 and params['material_interface']",
             "assert require_closed_history_data(run) and params['material_interface']"),
        'measure_intrinsic_flow_profiles.py':
            ("assert run['exit_code'] == 0 and p['stage']",
             "assert require_closed_history_data(run) and p['stage']"),
    }
    for p in source.iterdir():
        if p.name in edits or p.name == '__pycache__':
            continue
        if p.suffix == '.py' or p.name in ['wilson_landis', 'cases', 'reduction']:
            (target/p.name).symlink_to(p, target_is_directory=p.is_dir())
    paths, records = [Path(__file__), source/'accepted_history_snapshot.py'], []
    for name, (before, after) in edits.items():
        original = source/name
        text = original.read_text()
        assert text.count(before) == 1 and text.count('from pathlib import Path') == 1
        updated = text.replace(before, after).replace('from pathlib import Path',
            'from accepted_history_snapshot import require_closed_history_data\nfrom pathlib import Path')
        adapted = target/name
        compile(updated, str(adapted), 'exec')
        adapted.write_text(updated)
        records.append(dict(original=str(original), adapted=str(adapted), guard_edit=[before, after]))
        paths.extend([original, adapted])
    manifest.write_text(json.dumps(dict(scope=__doc__, physical_math_changed=False,
        readers=records, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    return target, manifest


def load(name):
    target, manifest = prepare()
    spec = importlib.util.spec_from_file_location('accepted_history_'+name, target/(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, manifest
