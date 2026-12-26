from pathlib import Path
from .secure import Client,clock
from .yard import generate,labels,trucks,resolve
from .learn import encoded,probability,decide,rule
from .decision import accept,reason
import numpy as np
import pandas as pd
import json,sys,time
from datetime import datetime, timezone
ARMS='ABCDEF'
def measure(m,X,model,seed):
    params=model['params']
    rng=np.random.default_rng(seed)
    records=[]
    threshold=model['threshold']
    with Client(params[6],params[7][0]) as client:
        setup=client.setup.copy()
        # Keep raw decrypted results inside this process. Only binary warnings leave it.
        for order,index in enumerate(rng.permutation(len(X))):
            item=X[index:index+1]
            t=clock()
            # Encode only. Apply the affine head in the appropriate branch.
            emb=encoder(item,model)
            fe=clock()-t
            local_start=clock()
            clear=float((emb@params[6])+params[7][0])
            pc=float(probability(clear,model))
            lc=bool(decide(pc,threshold))
            local_ms=clock()-local_start+fe
            b_start=clock()
            lb=bool(rule(item,model['margin'])[0])
            b_ms=clock()-b_start
            rec=dict(i=int(index),order=order,feature_ms=fe,C_prob=pc,C_warn=lc,C_ms=local_ms,B_warn=lb,B_ms=b_ms)
            seq=rng.permutation(['D','E'])
            rec['first']=seq[0]
            for arm in seq:
                value,stats=client.call(emb,arm)
                start=clock()
                valid=bool(np.isfinite(value))
                flag=valid and bool(decide(probability(value,model),threshold))
                stats.update(decision_ms=clock()-start,warn=flag,valid=valid)
                if arm=='D':assert abs(value-clear)<1e-10
                rec.update({arm+'_'+k:v for k,v in stats.items()})
            records.append(rec)
    return pd.DataFrame(records).sort_values('i').reset_index(drop=True),setup
def encoder(item,model):
    from .learn import lag
    p=[np.asarray(a) for a in model['params'][:6]]
    z=(item-np.asarray(model['mu']))/model['sd']
    h=np.tanh(z@p[0]+p[1])
    u=np.tanh(np.concatenate([h,lag(h,1),lag(h,2)],2)@p[2]+p[3]+h)
    return np.tanh(np.concatenate([u[:,-1],u[:,-3],u[:,-5]],1)@p[4]+p[5]+u[:,-1])[0]
def network(t,seed):
    rng=np.random.default_rng(seed)
    n=len(t)
    t['queue_ms']=rng.uniform(0,20,n)
    t['rtt_ms']=rng.uniform(25,55,n)
    t['loss']=rng.random(n)<.01
    for a in 'DE':
        t[a+'_wire_ms']=(t[a+'_request_B']+t[a+'_reply_B'])*8/50000
        t[a+'_ms']=t.feature_ms+t[a+'_compute_ms']-t[a+'_ipc_ms']+t[a+'_decision_ms']+t[a+'_wire_ms']+t.queue_ms+t.rtt_ms
    t['F_ms']=t.E_ms
    t['F_warn']=t.D_warn
    t['F_valid']=t.D_valid
    t['A_ms']=0.
    t['A_warn']=False
def policies(meta,t,Y):
    off,on=[resolve(meta,Y,a) for a in [False,True]]
    q={}
    c=meta.cutoff.to_numpy()
    for arm in ARMS:
        ms=t[arm+'_ms'].to_numpy()
        warn=t[arm+'_warn'].to_numpy()
        lost=(t.loss|~t[arm+'_valid']).to_numpy() if arm in 'DEF' else np.zeros(len(t),bool)
        a=accept(ms,c,warn,lost)
        data=dict(accepted=a,lost=lost,expired=(ms>c)&~lost if arm!='A' else lost,
            schedule_ms=np.ceil(ms/50)*50-ms,reason=[reason(*z) if arm!='A' else 'disabled' for z in zip(ms,c,warn,lost)])
        for k in off:data[k]=np.where(a,on[k],off[k])
        q.update({arm+'_'+k:v for k,v in data.items()})
    for name,v in [('on',on),('off',off)]:
        q.update({name+'_'+k:val for k,val in v.items()})
    return pd.concat([meta,t,pd.DataFrame(q)],axis=1)
def single():
    net=json.loads(Path('artifacts/model.json').read_text())
    m,x=generate('pilot')
    y=trucks(m)
    pred=decide(probability(encoded(x,net)[0],net),net['threshold'])
    off=resolve(m,y,False)
    on=resolve(m,y,True)
    idx=np.flatnonzero(pred&on['success']&~off['success']&(m.cutoff.to_numpy()>350))[0]
    m=m.iloc[[idx]].reset_index(drop=True)
    t,setup=measure(m,x[[idx]],net,74)
    network(t,137)
    r=policies(m,t,y[[idx]]).iloc[0]
    assert r.E_accepted and r.E_success and not r.off_success
    assert not accept(r.cutoff+1,r.cutoff,r.E_warn) and not accept(0,r.cutoff,r.E_warn,True)
    print('one crossing',r.id,'cutoff',r.cutoff,'ms. Timely, expired and missing tests passed.',setup)
def run(split,n=None,destination='data'):
    out=Path(destination)
    out.mkdir(exist_ok=True,parents=True)
    marker=out/(split+'.started')
    with marker.open('x') as f:f.write(datetime.now(timezone.utc).isoformat())
    m,x=generate(split,n)
    y=trucks(m)
    net=json.loads(Path('artifacts/model.json').read_text())
    s={'pilot':45,'test':982,'challenge':394}[split]
    t,setup=measure(m,x,net,s)
    network(t,s+1)
    r=policies(m,t,y)
    r['label']=labels(m,y)
    r.to_csv(out/(split+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
    (out/(split+'-setup.json')).write_text(json.dumps(setup,indent=2))
    print(split,len(m),r[[a+'_success' for a in ARMS]].mean().to_dict(),flush=True)
    return r
if __name__=='__main__':
    if sys.argv[1]=='one': single()
    else:run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None,sys.argv[3] if len(sys.argv)>3 else 'data')
