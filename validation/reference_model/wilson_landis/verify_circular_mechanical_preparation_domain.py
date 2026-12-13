"""Use the qualified preparation sampler with EOS metadata from the actual input.

The mechanical preparation has no transport metadata. Require explicit zero
grain compliance and two zero fluid moduli in the captured material block.
The underlying sampler and every spatial sample remain unchanged.
"""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import re
import sys
import verify_circular_preparation_admissibility as entry


def main():
    assert len(sys.argv) == 4 and sys.argv[2] == '--name'
    case, name = sys.argv[1], sys.argv[3]
    E = Path('validation/evidence/reference-model')
    receipt = E/(case+'.json')
    run = json.loads(receipt.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert run['parameters']['beta_s'] == 0
    assert run['parameters']['grain_compliance_choice'] == 'explicit_zero'
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    deck = Path(run['command'][run['command'].index('-i')+1])
    block = re.search(r'^  \[active\]\n.*?^  \[\]', deck.read_text(), re.M | re.S)
    assert block
    bulk = re.search(r'^    fluid_bulk = [\x27\x22]([^\x27\x22]+)[\x27\x22]$', block[0], re.M)
    assert bulk and list(map(float, bulk[1].split())) == [0., 0.]

    def metadata(text):
        value = json.loads(text)
        assert value == run
        value['parameters']['water_bulk'] = 0.
        return value

    entry.json = SimpleNamespace(loads=metadata, dumps=json.dumps)
    entry.main()
    output = E/(name+'.json')
    result = json.loads(output.read_text())
    result['mechanical_preparation_EOS_metadata'] = 'Both zero fluid moduli verified in captured material input; no sampler change.'
    result['bindings'].update({str(path): sha(path) for path in [Path(__file__), Path(entry.__file__), deck]})
    output.write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
