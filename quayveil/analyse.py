"""Primary analysis and diagnostics, in proportions, with equal layout weights."""
import numpy as np
import pandas as pd
import json,sys
from pathlib import Path
def contrast(m):
    rows=m.groupby('layout',sort=True)[['E_success','B_success','E_contact','B_contact']].mean()
    rows['delta']=rows.E_success-rows.B_success
    rows['risk']=rows.E_contact-rows.B_contact
    x=rows.delta.to_numpy()
    n=len(x)
    rows['without']=(sum(x)-x)/(n-1)
    rng=np.random.default_rng(5107)
    lo,hi=np.quantile(rng.choice(x,(20000,n)).mean(axis=1),[.025,.975])
    u=min(1.,rows.risk.mean()+np.sqrt(2*np.log(20)/n))
    return dict(delta=x.mean(),lo=lo,hi=hi,risk=rows.risk.mean(),riskUpper=u,
                passed=bool(lo>.02 and u<=.01)),rows
def table(m):
    out={}
    for a in 'ABCDEF':
        v=m.filter(regex=f'^{a}_').rename(columns=lambda s:s[2:])
        out[a]={k:float(v[k].mean()) for k in ['success','contact','hard','expired','lost','accepted']}
        out[a].update(count=int(v.success.sum()),finish=float((v.finish>0).mean()),onTime=float(((v.finish>0)&(v.finish<=6.5)).mean()),
          falseStop=float((v.accepted&(m.label==0)).mean()),completionMedian=float(v.finish[v.finish>0].median()),
          medianGap=float(v.gap[m.traffic!='empty'].median()),latePositive=int((v.warn&v.expired).sum()))
    return out
def check(m):
    assert m.id.is_unique and not m.isna().any().any()
    assert (m.F_ms==m.E_ms).all() and (m.F_lost==m.E_lost).all() and (m.D_warn==m.F_warn).all()
    assert m.E_valid.all() and m.D_valid.all()
    assert (m.C_warn==m.D_warn).all()
    for a in 'ABCDEF':
        ok=(m[a+'_finish']>0)&(m[a+'_finish']<=6.5)&~m[a+'_hard']&~m[a+'_contact']
        assert (ok==m[a+'_success']).all()
        act=m[a+'_warn']&~m[a+'_lost']&(m[a+'_ms']<=m.cutoff)
        assert (m[a+'_accepted']==act).all()
        assert np.array_equal(ok,np.where(act,m.on_success,m.off_success))
    ef=m.E_accepted!=m.F_accepted
    fd=m.F_accepted!=m.D_accepted
    ed=m.E_accepted!=m.D_accepted
    assert np.all(ed.astype(int)==ef.astype(int)+fd.astype(int)-2*(ef&fd).astype(int))
    return {k:int(a.sum()) for k,a in dict(ef=ef,fd=fd,ed=ed,overlap=ef&fd,
        scoreFlips=m.E_warn!=m.D_warn,immediateFlips=(m.E_warn!=m.D_warn)&(m.cutoff>=0),
        changedTrips=m.E_success!=m.D_success,benefit=m.E_success&~m.B_success,harm=m.B_success&~m.E_success).items()}
def report(m,out):
    assert len(m)==2048 and m.layout.nunique()==64 and m.groupby('layout').size().eq(32).all()
    checks=check(m)
    primary,rows=contrast(m)
    info=dict(run='QV1',n=len(m),layouts=len(rows),arms=table(m),**primary,**checks,
         p50=m.E_ms.median(),p95=m.E_ms.quantile(.95),bytes=int((m.E_request_B+m.E_reply_B).median()),
         threshold=json.loads(Path('artifacts/model.json').read_text())['threshold'])
    out=Path(out)
    out.mkdir(exist_ok=True,parents=True)
    rows.to_csv(out/'layouts.csv')
    pd.DataFrame(info['arms']).T.to_csv(out/'arms.csv')
    (out/'summary.json').write_text(json.dumps(info,indent=2))
    print(json.dumps(info,indent=2))
    return info
if __name__=='__main__':
    report(pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'data/test.csv.gz'),sys.argv[2] if len(sys.argv)>2 else 'artifacts')
