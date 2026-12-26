"""Clean QV1 table check, with no project imports or new simulation.
Pass the exported test.csv.gz as the sole argument. Requires NumPy.
"""
from collections import Counter
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np

EXPECTED = 'c9c4ef22c6bcb7e2bdca6e1adbb636b85e050a6a6fbcbefa7c364ac133da55e7'
path = Path(sys.argv[1]) if len(sys.argv)>1 else Path('test.csv.gz')
digest = hashlib.sha256(path.read_bytes()).hexdigest()
if digest != EXPECTED:
    raise ValueError('Only the archived QV1 test table is covered by this report.')
if not __debug__:
    raise ValueError('Enable Python assertions for this check.')
with gzip.open(path,'rt',encoding='utf-8',newline='') as fh:
    rows = sorted(csv.DictReader(fh),key=lambda r:(r['layout'],int(r['i'])))
assert len(rows) == 2048
assert [r['id'] for r in rows] == [f'T{g:03}-{i:02}' for g in range(64) for i in range(32)]
assert all(r['id'].startswith(r['layout']+'-') and r['split']=='test' for r in rows)
assert all(len(r)==len(rows[0]) and all(v not in ('',None) for v in r.values()) for r in rows)
assert sorted(int(r['order']) for r in rows)==list(range(2048))
assert len({(r['sx'],r['sy'],r['d'],r['sigma']) for r in rows}) == 64
assert len({(r['layout'],r['sx'],r['sy'],r['d'],r['sigma']) for r in rows}) == 64
def flag(k): return np.array([{'True':True,'False':False}[r[k]] for r in rows])
def num(k):
    a=np.array([float(r[k]) for r in rows])
    assert np.isfinite(a).all()
    return a

def count(x): return int(np.count_nonzero(x))
def changed(x,y): return count(x!=y)
label=num('label')==1
assert np.all(np.isin(num('label'),[0,1]))
threshold=.25
assert np.array_equal(num('C_prob')>=threshold,flag('C_warn'))
assert np.array_equal(flag('D_warn'),flag('F_warn'))
assert np.array_equal(flag('C_warn'),flag('D_warn'))
assert not flag('A_warn').any()
assert np.array_equal(flag('E_lost'),flag('F_lost'))
assert np.array_equal(num('E_ms'),num('F_ms'))
assert np.array_equal(flag('D_lost'),flag('E_lost'))
assert np.allclose((num('d')-num('speed')**2/4)*1000/num('speed')-100,num('budget_ms'))
assert np.array_equal(np.maximum(np.floor(num('budget_ms')/50)*50,-50),num('cutoff'))
for a in 'DE':
    assert flag(a+'_valid').all()
    wire_ms=(num(a+'_request_B')+num(a+'_reply_B'))*8/50000
    assert np.allclose(wire_ms,num(a+'_wire_ms'),atol=1e-7,rtol=0)
    stages=sum(num(a+'_'+key+'_ms') for key in ('encrypt','serial','deserial','eval','decrypt'))
    assert np.allclose(stages+num(a+'_ipc_ms'),num(a+'_compute_ms'),atol=1e-7,rtol=0)
    total_ms=num('feature_ms')+stages+num(a+'_decision_ms')+num('queue_ms')+num('rtt_ms')+wire_ms
    assert np.allclose(total_ms,num(a+'_ms'),atol=1e-7,rtol=0)
out={'source_sha256':digest, 'rows':len(rows),'families':64, 'arms':{}}
success={}
def endpoint(a,limit):
    finish=num(a+'_finish')
    return (finish>0)&(finish<=limit)&~flag(a+'_hard')&~flag(a+'_contact')
for a in 'ABCDEF':
    accepted=flag(a+'_accepted')
    lost=flag(a+'_lost')
    warn=flag(a+'_warn')
    assert np.array_equal(accepted,warn & ~lost & (num(a+'_ms')<=num('cutoff')))
    if a!='A':
        assert np.array_equal(flag(a+'_expired'),(num(a+'_ms')>num('cutoff'))&~lost)
    good=endpoint(a,6.5)
    assert np.array_equal(good,flag(a+'_success'))
    success[a]=good
    for k in ['finish','visible','gap','hard','contact','success']:
        actual=np.array([r[a+'_'+k] for r in rows])
        repl=np.array([r[('on_' if w else 'off_')+k] for r,w in zip(rows,accepted)])
        assert np.array_equal(actual,repl)
    out['arms'][a]=dict(clean=count(good),pct=100*count(good)/len(rows),hard=count(flag(a+'_hard')),
        contacts=count(flag(a+'_contact')),unfinished=count(num(a+'_finish')<0),
        positive=count(warn),accepted=count(accepted),late_positive=count(warn&flag(a+'_expired')),
        expired=count(flag(a+'_expired')),lost=count(lost),accepted_nonconflict=count(accepted&~label))

E,B=success['E'],success['B']
diff=(E.astype(float)-B).reshape(64,32).mean(1)
samples=np.random.default_rng(5107).choice(diff,size=(20000,64),replace=True).mean(1)
bounds=np.quantile(samples,[.025,.975])
loo=(diff.sum()-diff)/63
c_delta=(flag('E_contact').astype(float)-flag('B_contact')).reshape(64,32).mean(1)
upper=min(1,c_delta.mean()+math.sqrt(2*math.log(20)/64))
out['primary']=dict(estimate_pp=100*diff.mean(),ci95_pp=(100*bounds).tolist(),
    leave_one_out_pp=[100*loo.min(),100*loo.max()],
    layouts_positive=count(diff>0),layouts_negative=count(diff<0),layouts_equal=count(diff==0),
    E_only=count(E&~B),B_only=count(B&~E),both_good=count(E&B),both_fail=count(~E&~B),
    contact_difference_pp=100*c_delta.mean(),contact_upper95_pp=100*upper,
    joint_gate_pass=bool(bounds[0]>.02 and upper<=.01))
out['changes']={}
for k in ['warn','accepted','success','contact','hard','finish']:
    f=num if k=='finish' else flag
    d,e,h=[f(a+'_'+k) for a in 'DEF']
    overlap=count((d!=h)&(h!=e))
    if k!='finish':
        assert changed(e,d)==changed(e,h)+changed(h,d)-2*overlap
    out['changes'][k]=dict(E_D=changed(e,d),E_F=changed(e,h),F_D=changed(h,d),overlap=overlap)

out['diagnostics']={
    'active_threshold_D_only_clean':count(success['D']&~E),
    'active_threshold_E_only_clean':count(E&~success['D']),
    'initially_visible':count(num('A_visible')==0),
    'E_accepted_after_first_visibility':count(flag('E_accepted') & (num('E_visible')>=0) & (num('E_visible')<num('E_ms'))),
    'E_proxy_arrival_median_ms':float(np.median(num('E_ms'))),
    'E_proxy_arrival_p95_ms':float(np.quantile(num('E_ms'),.95)),
    'E_median_bytes':float(np.median(num('E_request_B')+num('E_reply_B')))}
for name,mask in [('no_feasible_tick',num('cutoff')<0),('zero_only',num('cutoff')==0),('positive_budget',num('cutoff')>0)]:
    out['diagnostics'][name]=dict(n=count(mask), E_late_positives=count(mask&flag('E_warn')&flag('E_expired')),
        D_late_positives=count(mask&flag('D_warn')&flag('D_expired')),E_lost_positives=count(mask&flag('E_warn')&flag('E_lost')))
out['exploratory_slices']={}
occupied=np.array([r['traffic']!='empty' for r in rows])
for name,mask in [('not_visible_at_trigger',num('A_visible')!=0),('occluded_vehicle_and_positive',occupied&(num('cutoff')>0)&(num('A_visible')!=0)),('positive_budget',num('cutoff')>0)]:
    out['exploratory_slices'][name]=dict(n=count(mask),E=count(mask&E),B=count(mask&B),C=count(mask&success['C']))
out['exploratory_deadlines']={}
for limit in [6,6.5,7,8]:
    out['exploratory_deadlines'][str(limit)]={a:count(endpoint(a,limit)) for a in 'BCE'}
out['exploratory_E_vs_B_by_type']={}
for t in sorted(set(r['traffic'] for r in rows)):
    mask=np.array([r['traffic']==t for r in rows])
    out['exploratory_E_vs_B_by_type'][t]=dict(n=count(mask),E_only=count(mask&E&~B),B_only=count(mask&B&~E))
print(json.dumps(out,indent=2))
