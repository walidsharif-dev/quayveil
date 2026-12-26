from datetime import datetime,timezone,timedelta
from pathlib import Path
import json,hashlib,sys
from quayveil.yard import SPLITS
out=Path('artifacts/lock.json')
def dig(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
if '--create' in sys.argv:
    assert not Path('data/test.started').exists()
    files=['docs/PROTOCOL.md','requirements.txt','lock.py','artifacts/model.json','data/pilot.csv.gz',*sorted(map(str,Path('quayveil').glob('*.py'))),*map(str,Path('tests').glob('*.py'))]
    manifest={s:{'seed':seed,'prefix':prefix,'families':n or 64,'per_family':m,'id_digest':hashlib.sha256((','.join(f'{prefix}{i:03d}-{j:02d}' for i in range(n or 64) for j in range(m))).encode()).hexdigest()} for s,(prefix,seed,n,m) in SPLITS.items()}
    with out.open('x') as f:json.dump(dict(locked=datetime.now(timezone(timedelta(hours=8))).isoformat(),splits=manifest,sha256={p:dig(p) for p in files}),f,indent=2)
lock=json.loads(out.read_text())
for p,h in lock['sha256'].items():assert dig(p)==h,p
print('Verified private lock',lock['locked'],dig(out))
