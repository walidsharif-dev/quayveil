from pathlib import Path
import pandas as pd
import numpy as np
import json
from quayveil.yard import generate,resolve,trucks
m=pd.read_csv('data/test.csv.gz')
r,X=generate('test',64)
Y=trucks(r)
assert r.id.equals(m.id)
cuts={'helpful':m.E_accepted&m.E_success&~m.off_success&(m.label==1),
  'late':m.E_expired&m.E_warn&m.C_accepted&~m.E_success&m.C_success,
  'false alarm':m.E_accepted&(m.label==0)&~m.E_success&m.off_success,
  'unchanged':~m.E_accepted&~m.B_accepted&~m.C_accepted&m.E_success&(m.traffic=='steady'),
  'counterexample':m.B_success&~m.E_success&~m.E_warn&m.B_accepted}
replays=[]
used=set()
for kind,mask in cuts.items():
    # First complete, initially hidden, non-lost encounter with the indicated outcome.
    mask &= (m.off_visible>0)&(m.cutoff>0)&(~m.E_lost)&(m.traffic!='empty')
    pool=[i for i in m.index[mask] if i not in used]
    if not pool:continue
    i=pool[0]
    used.add(i)
    row=m.iloc[i]
    item={k:row[k] for k in 'id speed d sx sy cutoff label'.split()}
    item.update(y=Y[i].round(8).tolist(),history=X[i].tolist(),kind=kind)
    for name,advise in [('on',True),('off',False)]:
        tr=resolve(r.iloc[[i]],Y[[i]],advise,True)
        item[name]={k:v[0].tolist() for k,v in tr.items() if k!='gap'}
        assert tr['success'][0]==row[name+'_success']
    for a in 'BCE':
        item[a]={k:row[a+'_'+k] for k in ['ms','warn','lost','accepted']}
    item['C']['prob']=row.C_prob
    replays.append(item)
    print(item['id'],item['kind'],item['cutoff'],item['E']['ms'])
def clean(v):return v.item()
Path('artifacts/replays.json').write_text(json.dumps(replays,default=clean))
