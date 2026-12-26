"""Secondary analyses, run after the locked report. No new encryption measurements."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from quayveil.yard import *
from quayveil.train import get_training
from quayveil.learn import *
from quayveil.decision import accept
from quayveil.analyse import contrast
O=Path('artifacts')
net=json.loads((O/'model.json').read_text())
m=pd.read_csv('data/test.csv.gz')
test,x=generate('test',64)
Y=trucks(test)
assert np.array_equal(m.label,labels(test,Y))
assert np.array_equal(test.id,m.id)
assert np.allclose(probability(encoded(x,net)[0],net),m.C_prob,rtol=1e-10,atol=1e-10)
tx,ty,vx,vy=get_training()
y=m.label.to_numpy()
scores=baselines(tx,ty,vx,vy,x,y)
scores['TCN']=metrics(y,m.C_prob.to_numpy(),m.C_warn.to_numpy())
scores['rule']=dict(precision=precision_score(y,m.B_warn),recall=recall_score(y,m.B_warn))
scores['TCN_no_history']={}
nh=fit(np.repeat(tx[:,-1:],8,axis=1),ty,29)
freeze=lambda x:encoded(np.repeat(x[:,-1:],8,axis=1),nh)[0]
nh['cal']=calibrate(freeze(vx),vy)
pv=probability(freeze(vx),nh)
p=probability(freeze(x),nh)
grid=np.linspace(.1,.9,17)
scores['TCN_no_history']=metrics(y,p,p>=grid[select(vy,[pv>=t for t in grid])])
pd.DataFrame(scores).T.to_csv(O/'models.csv')
rows=[]
for a in 'DE':
 for key in ['feature_ms',a+'_encrypt_ms',a+'_serial_ms',a+'_deserial_ms',a+'_eval_ms',a+'_decrypt_ms',a+'_decision_ms',a+'_compute_ms',a+'_ipc_ms',a+'_request_B',a+'_reply_B','rtt_ms','queue_ms',a+'_wire_ms',a+'_ms',a+'_schedule_ms']:
    v=m.loc[m.order>0,key]
    rows.append(dict(arm=a,metric=key,n=len(v),cold=m.loc[m.order==0,key].iloc[0],p50=v.median(),p95=v.quantile(.95),p99=v.quantile(.99)))
pd.DataFrame(rows).to_csv(O/'latency.csv',index=False)
m['B_minus_A']=m.B_success.astype(float)-m.A_success
m['E_minus_B']=m.E_success.astype(float)-m.B_success
m['C_minus_B']=m.C_success.astype(float)-m.B_success
m['E_minus_C']=m.E_success.astype(float)-m.C_success
m['E_minus_D']=m.E_success.astype(float)-m.D_success
def mean_ci(series):
    z=series.groupby(m.layout).mean().to_numpy()
    rg=np.random.default_rng(5107)
    return (z.mean(),*np.quantile(rg.choice(z,(20000,len(z))).mean(axis=1),[.025,.975]))
diff=pd.DataFrame({k:mean_ci(m[k]) for k in m if '_minus_' in k},index=['estimate','lo','hi']).T
diff.to_csv(O/'contrasts.csv')
rate=m.groupby('traffic').agg(n=('id','size'),conflicts=('label','mean'),b=('B_success','mean'),c=('C_success','mean'),e=('E_success','mean'),hard=('E_hard','mean'),contact=('E_contact','mean'),expired=('E_expired','mean'))
rate.to_csv(O/'traffic.csv')
# Fixed counterfactual speed and visibility, recalculating local decisions for each geometry.
# For these new combinations we use the conventional neural score with the measured latency series.
sweep=[]
for speed in [None,3.4,4.4]:
 for side in ([None] if speed is None else [1.35,2.85]):
    if speed is not None:
        mt=test.copy()
        mt['speed']=speed
        mt['sx']=side
        mt['sy']=3.
        mt['cutoff']=last_tick(mt.d.to_numpy(),np.repeat(speed,len(mt)))*50
        xx=x.copy()
        xx[:,:,4]=speed;xx[:,:,6]=side;xx[:,:,7]=3.
        warn=probability(encoded(xx,net)[0],net)>=net['threshold']
        b=rule(xx,net['margin'])
        off,on=[resolve(mt,Y,g)['success'] for g in (False,True)]
        c=mt.cutoff.to_numpy()
    else:
        warn=m.E_warn
        b=m.B_warn
        c=m.cutoff
        off,on=m.off_success,m.on_success
    base=np.where(accept(m.B_ms,c,b),on,off)
    for late in range(0,1001,50):
        sel=accept(m.E_ms+late,c,warn,m.E_lost)
        ss=np.where(sel,on,off)
        v,lo,hi=mean_ci(pd.Series(ss.astype(float)-base))
        sweep.append(dict(speed=speed or 'observed',setback=side or 'observed',extra_ms=late,E=ss.mean(),B=base.mean(),delta=v,lo=lo,hi=hi))
pd.DataFrame(sweep).to_csv(O/'delay.csv',index=False)
Y2=trucks(test,True)
off2,on2=[resolve(test,Y2,z) for z in (False,True)]
rob=pd.DataFrame({'id':m.id})
for a in 'ABCDEF':
    rob[a]=np.where(m[a+'_accepted'],on2['success'],off2['success'])
rob.to_csv(O/'yield.csv',index=False)
print('yielding',rob.iloc[:,1:].mean().to_dict())
print(pd.DataFrame(scores).T,rate,diff)
