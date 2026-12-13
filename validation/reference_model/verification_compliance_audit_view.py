"""Expose actual verification-unit EOS data to the qualified physical readers.

The generic verification factory stores fluid bulk moduli and capillarity in
its input/options rather than its material metadata. This audit-only view
derives those entries from the captured deck. Original receipts and outputs
remain unchanged; linked fields are identical bytes, not another execution.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name',required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.case+'.json')
    out = E/(args.name+'.json')
    assert not out.exists()
    run = json.loads(source.read_text())
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert run['parameters']['stage']=='coupled_loading'
    for path,digest in run['bindings'].items(): assert sha(path)==digest,path
    deck = Path('.agent-runtime/reference-model')/args.case/'flow.i'
    assert sha(deck)==run['input_sha256']
    block = re.findall(r'^  \[active\]\n(.*?)^  \[\]',deck.read_text(),re.M|re.S)
    assert len(block)==1
    fluid = re.findall(r"^    fluid_bulk = '([^']+)'$",block[0],re.M)
    assert len(fluid)==1
    bulks = [float(value) for value in fluid[0].split()]
    assert len(bulks)==2 and bulks[1]==run['parameters']['water_bulk']
    def scalar(key,default=None):
        value = re.findall(r'^    '+key+r' = ([^\n]+)$',block[0],re.M)
        if not value:
            assert default is not None
            return default
        assert len(value)==1
        return float(value[0].strip("'"))
    # The active material declares the omitted capillary offset to be zero.
    material_source = Path('moose_app/src/materials/ADReferenceDamageEnergy.C')
    assert '"capillary_offset", 0' in material_source.read_text()
    values = dict(gas_bulk=bulks[0],water_bulk=bulks[1],
                  capillary_offset=scalar('capillary_offset',0.),
                  capillary_curvature=scalar('capillary_curvature',0.))
    assert scalar('beta_s')==run['parameters']['beta_s']
    view = copy.deepcopy(run)
    for key,value in values.items():
        if key in view['parameters']['material']: assert view['parameters']['material'][key]==value
        view['parameters']['material'][key] = value
    view.update(audit_view_only=True,audit_view_scope=__doc__,source_execution_case=args.case,
                source_execution_receipt=str(source),actual_EOS_metadata=values)
    extra = [Path(__file__),source,deck,material_source]
    for suffix in ['.e','.csv']:
        original = Path('build/reference-model')/(args.case+suffix)
        link = original.with_name(args.name+suffix)
        assert not link.exists() and original.exists()
        link.symlink_to(original.resolve())
        assert sha(link)==sha(original)==run['bindings'][str(original)]
        extra.append(link)
    view['bindings'].update({str(path):sha(path) for path in extra})
    out.write_text(json.dumps(view,indent=2)+'\n')
    print(out,values,flush=True)


if __name__=='__main__':
    main()
