"""Retain sampling-window profiles when the preferred opening fit is absent.

Physical fields, section integration and finite-compliance reconstruction are
unchanged. A missing fit leaves the candidate-opening interval unavailable;
the prescribed sampling window never becomes an aperture.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

import measure_accepted_history_sections as sections
from accepted_history_section_readers import prepare


def load_window(name):
    assert name == 'measure_intrinsic_flow_profiles'
    folder, base_manifest = prepare()
    original = folder/(name+'.py')
    target = Path('.agent-runtime/accepted-history-window-flow-reader-r1').resolve()
    manifest = target/'reader-manifest.json'
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if not manifest.exists():
        target.mkdir(exist_ok=False)
        for p in folder.iterdir():
            if p.name in [name+'.py', 'reader-manifest.json', '__pycache__']:
                continue
            (target/p.name).symlink_to(p.resolve(), target_is_directory=p.is_dir())
        text = original.read_text()
        edits = [
            ("if 'primary_candidate' not in row or 'sampling_section_geometry' not in row:",
             "if 'sampling_section_geometry' not in row:"),
            ("if row['primary_candidate']['opening'] > 0:",
             "if 'primary_candidate' in row and row['primary_candidate']['opening'] > 0:"),
            ("reason='No intact-side opening candidate or current section geometry.'",
             "reason='No current sampling-section geometry.'"),
        ]
        for before, after in edits:
            assert text.count(before) == 1, before
            text = text.replace(before, after)
        adapted = target/(name+'.py')
        compile(text, str(adapted), 'exec')
        adapted.write_text(text)
        paths = [Path(__file__), original, adapted, base_manifest]
        manifest.write_text(json.dumps(dict(scope=__doc__, physical_expressions_changed=False,
            selection_edits=edits, bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    for p, h in json.loads(manifest.read_text())['bindings'].items():
        assert sha(p) == h, p
    spec = importlib.util.spec_from_file_location('accepted_history_window_profiles', target/(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, manifest


def main():
    assert '--mode' in sys.argv and sys.argv[sys.argv.index('--mode')+1] == 'flow'
    name = sys.argv[sys.argv.index('--name')+1]
    sections.load = load_window
    sections.main()
    output = Path('validation/evidence/reference-model')/(name+'.json')
    result = json.loads(output.read_text())
    result.update(window_profile_scope=__doc__, sampling_window_is_not_aperture=True,
        physical_side_identification_accepted=False, slit_conductance_verified=False)
    result['bindings'][str(Path(__file__))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    output.write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
