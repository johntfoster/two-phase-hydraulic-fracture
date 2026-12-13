#!/usr/bin/env python3
"""Verify or restore losslessly archived generated checkpoints."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,tarfile


def digest(stream):
    h=hashlib.sha256()
    for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('--restore',action='store_true')
    a=p.parse_args();root=Path(__file__).resolve().parents[1]
    data=json.loads(a.manifest.read_text());archive=root/data['archive']
    with archive.open('rb') as stream:assert digest(stream)==data['archive_sha256']
    expected={r['path']:r for r in data['files']}
    prefix=Path('build/reference-model')/(data['case']+'_cp')
    for name in expected:
        path=Path(name)
        assert not path.is_absolute() and '..' not in path.parts and path.is_relative_to(prefix)
    if a.restore:
        needed=sum(r['size'] for r in expected.values() if not (root/r['path']).exists())
        assert shutil.disk_usage(root).free>needed+2*1024**3,'Insufficient restore headroom above2GiB.'
    with tarfile.open(archive,'r:gz') as tar:
        members={m.name:m for m in tar.getmembers()}
        assert set(members)==set(expected)
        for name,record in expected.items():
            member=members[name];assert member.isfile() and member.size==record['size']
            with tar.extractfile(member) as stream:assert digest(stream)==record['sha256'],name
            if not a.restore:continue
            target=root/name
            for parent in [target,*target.parents]:
                if parent==root:break
                assert not parent.is_symlink(),parent
            if target.exists():
                with target.open('rb') as stream:assert digest(stream)==record['sha256']
                continue
            target.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(member) as stream,target.open('xb') as out:
                shutil.copyfileobj(stream,out)
                out.flush();os.fsync(out.fileno())
            with target.open('rb') as stream:assert digest(stream)==record['sha256']
            os.chmod(target,record['mode']);os.utime(target,ns=(record['mtime_ns'],record['mtime_ns']))
    print('Restored' if a.restore else 'Verified',data['case'],len(expected),'checkpoint files')


if __name__=='__main__':main()
