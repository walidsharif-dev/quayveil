"""SI units. Cart front x, truck centre y. Fixed 50 ms controller clock."""
import numpy as np
import pandas as pd
DT=.05
T=np.arange(161)*DT
SPLITS={'train':('R',121,140,36),'validation':('V',231,32,32),'pilot':('P',351,12,24),
        'challenge':('H',431,12,24),'test':('T',571,None,32)}
FEATURES='y v_truck age missing speed d sx sy'.split()
def budget(d,v):
    return np.where(np.asarray(v)>0,(np.asarray(d)-np.asarray(v)**2/4)/np.maximum(v,1e-9)-.10,-np.inf)
def last_tick(d,v):
    # Enumerate potential brake starts and integrate an entire bounded braking manoeuvre.
    d,v=np.broadcast_arrays(np.asarray(d,dtype=float),np.asarray(v,dtype=float))
    if np.any(v<=0): raise ValueError('positive approach speed required')
    rem=v.copy()
    dist=0.*rem
    while np.any(rem>0):
        h=np.minimum(DT,rem/2)
        dist+=rem*h-h*h
        rem=np.maximum(0,rem-2*DT)
    answer=np.full(d.shape,-1,dtype=int)
    for i in range(int(np.ceil(np.max(d/v)/DT))+1):
        answer=np.where((i+2)*DT*v+dist<=d+1e-9,i,answer)
    return answer
def generate(split,n_test=None):
    prefix,seed,n,m=SPLITS[split]
    rng=np.random.default_rng(seed)
    if split=='test': n=n_test
    N=n*m
    def family(lo,hi):return np.repeat(rng.uniform(lo,hi,n),m)
    def u(lo,hi):return rng.uniform(lo,hi,N)
    # Independent layout and driving parameters for each cluster, no trajectory is reused.
    sx=family(1.15,3.1)
    sy=family(1.85,4.5)
    d=family(4.7,7.5)
    sigma=family(.05,.28)
    pace=family(.86,1.14)
    speed=u(3.1,4.8)
    kind=rng.choice(['empty','steady','near','stop_go','turn','accelerate'],N,
                    p=[.12,.30,.16,.16,.12,.14])
    speed_y0=u(2.5,5.0)*pace
    tgt=(d+3.2)/speed+u(-1.6,2.2)
    ix=kind=='near'
    tgt[ix]=((d+5.3)/speed+2.35/speed_y0+u(.02,.5))[ix]
    y0=-np.maximum(3.4,speed_y0*tgt)
    v0=np.where(kind=='stop_go',u(.5,2.3),speed_y0)
    acc=np.select([kind=='stop_go',kind=='accelerate',kind=='turn'],[-1.7,1.,-.6],0.)
    # A turn is approximated by leaving the conflict lane at the near edge.
    y0=np.where(kind=='turn',np.minimum(y0,-4.5),y0)
    y0=np.where(kind=='empty',-120.,y0)
    v0=np.where(kind=='empty',0,v0)
    wait=u(.65,1.7)
    hist=[]
    age=np.zeros(N)
    for j in range(8):
        t=(j-7)*.15
        y=y0+t*v0+.5*acc*t*t
        v=v0+acc*t
        loss=(rng.random(N)<.08)&(j!=0)
        age=np.where(loss,age+.15,0.)
        z=y+rng.normal(size=N)*sigma
        w=np.maximum(0,v+rng.normal(size=N)*sigma*1.5)
        if j:
            z=np.where(loss,hist[-1][:,0],z)
            w=np.where(loss,hist[-1][:,1],w)
        z=np.where(kind=='empty',-32,z)
        w=np.where(kind=='empty',0,w)
        hist.append(np.column_stack([z,w,age,loss,speed,d,sx,sy]))
    X=np.stack(hist,axis=1)
    ids=[f'{prefix}{i//m:03d}-{i%m:02d}' for i in range(N)]
    meta=pd.DataFrame(dict(id=ids,layout=[x.split('-')[0] for x in ids],split=split,sx=sx,sy=sy,d=d,speed=speed,
                           sigma=sigma,traffic=kind,v0=v0,y0=y0,wait=wait))
    meta['budget_ms']=budget(d,speed)*1e3
    meta['cutoff']=last_tick(d,speed)*50
    return meta,X
def trucks(meta,yielding=False):
    y=meta.y0.to_numpy().copy()
    v=meta.v0.to_numpy().copy()
    k=meta.traffic.to_numpy()
    pause=meta.wait.to_numpy()
    q=[y.copy()]
    for t in T[:-1]:
        a=np.select([k=='stop_go',k=='accelerate',k=='turn'],[np.where(t<pause,-1.7,1.8),1.,-.6],0.)
        if yielding:
            # A fraction yield to the approaching cart under a fixed right-of-way convention.
            mask=(meta.wait.to_numpy()<=1.10)&(meta.y0.to_numpy()<-3.0-meta.v0.to_numpy()**2/6)
            a=np.where(mask,np.where(t<3.7,-3.,1.8),a)
        nv=np.clip(v+DT*a,0.,6.5)
        y=y+.5*(v+nv)*DT
        y=np.where(k=='turn',np.minimum(y,-3.3),y)
        q.append(y.copy())
        v=nv
    return np.stack(q,axis=1)
def labels(meta,Y):
    # Invert monotone centre tracks at the two boundaries with linear interpolation.
    def first(b):
        mask=Y>=b
        i=np.maximum(1,mask.argmax(axis=1))
        r=np.arange(len(i))
        return np.where(mask.any(axis=1),DT*(i-1+(b-Y[r,i-1])/np.maximum(1e-12,Y[r,i]-Y[r,i-1])),np.inf)
    enter=(meta.d.to_numpy()+1.1)/meta.speed.to_numpy()
    leave=(meta.d.to_numpy()+5.3)/meta.speed.to_numpy()
    return ((first(-2.35)<=leave)&(first(2.35)>=enter)).astype(int)
def resolve(meta,Y,advise,trace=False):
    # Either no advice or one accepted reservation for the last gentle-braking tick.
    x=-2.-meta.d.to_numpy()
    v=free=meta.speed.to_numpy()
    sx=meta.sx.to_numpy()
    sy=meta.sy.to_numpy()
    start=meta.cutoff.to_numpy()//50+2
    N=len(x)
    gentle=np.asarray(advise)&(start>=2)
    hard=np.zeros(N,bool)
    contact=hard.copy()
    emergency=hard.copy()
    stopped=hard.copy()
    hard_start=np.full(N,1000)
    resume=np.full(N,1000)
    visible=np.full(N,-1)
    finish=np.full(N,-1.)
    gap=np.full(N,np.inf)
    path=[x.copy()] if trace else []
    for j,t in enumerate(T[:-1]):
        y=Y[:,j]
        w=(Y[:,j+1]-y)/DT if j==0 else (y-Y[:,j-1])/DT
        # Trusted onboard tracker after line of sight. First velocity uses instantaneous v0.
        if j==0:w=meta.v0.to_numpy()
        see=((x>=-sx)|(y>=-sy)|(((-x)-sx)*(-y)<(-x)*sy))&(y>-90)
        visible=np.where(see&(visible<0),j*50,visible)
        # A forward local conflict prediction, recomputed as the vehicle slows.
        earliest=(-.9-x)/np.maximum(v,.1)
        latest=(3.3-x)/np.maximum(v,.1)
        is_threat=see&(x<-.9)&(y<=2.35)&(y+w*np.maximum(earliest,0)<2.55)&(y+w*np.minimum(latest,3.)>=-2.55)
        # Never cancel a hard stop. Only invoke one when a gentle stop at the line is not under way.
        need=is_threat&(v>.05)&(x+v*.10+v*v/4>-2.+1e-8)&(x+v*v/4>-.9-1e-8)
        emergency|=need&(~stopped)
        hard_start=np.where(emergency,np.minimum(hard_start,j+2),hard_start)
        braking=(gentle&(j>=start))|emergency
        dec=np.where(j>=hard_start,5.5,np.where(gentle&(j>=start),2.,0.))
        newstop=braking&(v<1e-7)&(~stopped)
        stopped|=newstop
        resume=np.where(newstop,j+8,resume)
        hold=see&(y<=2.35)&(y+w*2.7>=-2.55)
        depart=stopped&(j>=resume)&(~hold)
        # Once released, the same local emergency rule continues to apply.
        stopped&=~depart
        gentle&=~depart
        emergency&=~depart
        hard_start=np.where(depart,1000,hard_start)
        dec=np.where(depart,0,dec)
        a=np.where(dec>0,-dec,np.where(braking,0,np.where(v<free,1.8,0)))
        nv=np.clip(v+DT*a,0.,free)
        hard|=(a<=-4.)&(v>0)
        h=np.where(a<0,np.minimum(DT,v/np.maximum(-a,1e-9)),DT)
        nx=x+v*h+.5*a*h*h
        nx=np.where(a>0,x+.5*(v+nv)*DT,nx)
        # Exact intersection on linearly interpolated tick endpoints.
        dx=np.maximum(nx-x,1e-15)
        dy=np.maximum(Y[:,j+1]-y,1e-15)
        low=np.maximum(0,np.maximum((-.9-x)/dx,(-2.35-y)/dy))
        high=np.minimum(1,np.minimum((3.3-x)/dx,(2.35-y)/dy))
        contact|=(low<=high)
        gap=np.minimum(gap,np.hypot(np.maximum(0,np.maximum(-.9-nx,nx-3.3)),np.maximum(0,np.abs(Y[:,j+1])-2.35)))
        finish=np.where((nx>3.3)&(finish<0),round(t+DT,3),finish)
        x,v=nx,nv
        if trace:path.append(x.copy())
    out=dict(success=(~contact)&(~hard)&(finish>0)&(finish<=6.5),contact=contact,hard=hard,finish=finish,visible=visible,
             gap=np.where(contact,0,gap))
    if trace:out['x']=np.stack(path,axis=1)
    return out
