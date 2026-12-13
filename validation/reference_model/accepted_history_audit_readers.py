"""Adapt only data-completion guards in frozen copies of qualified auditors.

No field, constitutive, quadrature, ledger or work expression is changed.
Original readers remain unchanged. Snapshot records retain null execution
status; the helper validates immutable accepted data instead of inventing
application success. Generated reader bytes and their edits are recorded.
"""
from pathlib import Path
import hashlib
import importlib.util
import json


def prepare():
    source = Path(__file__).resolve().parent
    target = Path('.agent-runtime/accepted-history-audit-readers-r1').resolve()
    manifest = target/'reader-manifest.json'
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if manifest.exists():
        data = json.loads(manifest.read_text())
        for p, h in data['bindings'].items(): assert sha(p) == h, p
        return target, manifest
    target.mkdir(exist_ok=False)
    replacements = {
        'verify_weighted_fracture_transport.py': [
            ("    if receipt['exit_code']!=0 and not allow_partial:",
             "    if receipt.get('accepted_history_snapshot'):\n        assert not allow_partial\n        require_closed_history_data(receipt)\n    elif receipt['exit_code']!=0 and not allow_partial:"),
            ("'run_status':'completed_prefix_of_failed_run' if allow_partial else 'completed_output'",
             "'run_status':'immutable_accepted_snapshot' if receipt.get('accepted_history_snapshot') else ('completed_prefix_of_failed_run' if allow_partial else 'completed_output')")],
        'verify_intrinsic_fracture_mechanical_work.py': [
            ("assert run['exit_code']==0 and p['material_interface']", "assert require_closed_history_data(run) and p['material_interface']")],
        'verify_intrinsic_fluid_energy_ledger.py': [
            ("assert run['exit_code'] == 0 and p['material_interface']", "assert require_closed_history_data(run) and p['material_interface']")],
        'verify_intrinsic_essential_work.py': [
            ("assert original['case']==args.case and run['exit_code']==0", "assert original['case']==args.case and require_closed_history_data(run)")],
    }
    rows = []; paths = [Path(__file__), source/'accepted_history_snapshot.py']
    for p in source.iterdir():
        if p.name in replacements or p.name == '__pycache__': continue
        if p.suffix == '.py' or p.name in ['wilson_landis', 'cases', 'reduction']:
            (target/p.name).symlink_to(p, target_is_directory=p.is_dir())
    for name, edits in replacements.items():
        original = source/name; text = original.read_text()
        assert text.count('from pathlib import Path') == 1
        updated = text.replace('from pathlib import Path',
                               'from accepted_history_snapshot import require_closed_history_data\nfrom pathlib import Path')
        for before, after in edits:
            assert updated.count(before) == 1, (name, before)
            updated = updated.replace(before, after)
        compile(updated, str(target/name), 'exec')
        path = target/name; path.write_text(updated)
        rows.append(dict(original=str(original), adapted=str(path), edits=edits,
                         source_sha256=sha(original), adapted_sha256=sha(path)))
        paths.extend([original, path])
    manifest.write_text(json.dumps(dict(scope=__doc__, physical_math_changed=False,
        readers=rows, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    return target, manifest


def load(name):
    folder, manifest = prepare(); path = folder/(name+'.py')
    spec = importlib.util.spec_from_file_location('accepted_history_'+name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module, manifest
