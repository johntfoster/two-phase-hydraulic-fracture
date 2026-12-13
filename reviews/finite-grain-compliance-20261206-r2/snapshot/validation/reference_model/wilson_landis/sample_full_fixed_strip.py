"""Extend Figure2 profile output to the source's full transverse plotting range.

The fixed-strip equations, material, controls and integrated flow are unchanged.
Only LineValueSampler endpoints and point count change in fresh input decks.
"""
from pathlib import Path
import hashlib,json,sys
import fixed_strip_explicit_grain as entry


def main():
    assert '--mode' in sys.argv and sys.argv[sys.argv.index('--mode')+1]=='profiles'
    assert '--name' in sys.argv;name=sys.argv[sys.argv.index('--name')+1]
    original=entry.generate
    def generate(*args,**kwargs):
        metadata=original(*args,**kwargs);path=Path(args[0]);old=path.read_text();text=old
        changes=[("start_point = '96 0 0'","start_point = '90 0 0'"),
                 ("end_point = '104 0 0'","end_point = '110 0 0'"),
                 ('num_points = 801','num_points = 2001')]
        for before,after in changes:
            assert text.count(before)==1; text=text.replace(before,after)
        restored=text
        for before,after in reversed(changes):restored=restored.replace(after,before)
        assert restored==old;path.write_text(text)
        metadata.update(profile_output_changes=changes,profile_reference_normal_window=[-10.,10.],
                        only_physical_input_changes='one-solid interface and explicit zero compliance; profile output changes separately recorded')
        return metadata
    entry.generate=generate;entry.main()
    target=Path('validation/evidence/reference-model')/(name+'.json');result=json.loads(target.read_text())
    result.update(full_profile_scope=__doc__)
    result['bindings'][str(Path(__file__))]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    target.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
