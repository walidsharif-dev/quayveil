"""Two-block temporal network. Causal taps at t, t-1, t-2, t-4. Manual Adam updates."""
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,brier_score_loss,precision_score,recall_score
def lag(x,i):
    return np.pad(x[:,:-i],((0,0),(i,0),(0,0)))
def fwd(z,p):
    h=np.tanh(z@p[0]+p[1])
    q=np.concatenate([h,lag(h,1),lag(h,2)],2)
    u=np.tanh(q@p[2]+p[3]+h)
    r=np.concatenate([u[:,-1],u[:,-3],u[:,-5]],1)
    emb=np.tanh(r@p[4]+p[5]+u[:,-1])
    return emb@p[6]+p[7],(z,h,q,u,r,emb)
def grad(y,v,p,s):
    z,h,q,u,r,emb=s
    e=(expit(v)-y)/len(y)
    g=[None]*8
    g[6]=emb.T@e
    g[7]=e.sum(keepdims=True)
    de=(e[:,None]*p[6])*(1-emb**2)
    g[4],g[5]=r.T@de,de.sum(0)
    du=np.zeros_like(u)
    du[:,-1]=de
    for j,part in enumerate(np.split(de@p[4].T,3,axis=1)):du[:,-1-2*j]+=part
    du*=1-u**2
    g[2],g[3]=q.reshape(-1,48).T@du.reshape(-1,16),du.sum((0,1))
    dh=du.copy()
    for j,part in enumerate(np.split(du@p[2].T,3,axis=2)):dh[:,:8-j]+=part[:,j:]
    dh*=1-h**2
    g[0],g[1]=z.reshape(-1,z.shape[-1]).T@dh.reshape(-1,16),dh.sum((0,1))
    return g
def fit(x,y,seed,epochs=20):
    rng=np.random.default_rng(seed)
    mu=x.mean((0,1))
    sd=x.std((0,1)).clip(.01)
    z=(x-mu)/sd
    p=[]
    for w in [z.shape[-1],48,48]:p.extend([rng.normal(0,1/np.sqrt(w),(w,16)),np.zeros(16)])
    p.extend([rng.normal(0,.2,16),np.zeros(1)])
    m=[0.]*8
    v=[0.]*8
    t=0
    for epoch in range(epochs):
        for ids in np.array_split(rng.permutation(len(x)),int(np.ceil(len(x)/128))):
            t+=1
            score,state=fwd(z[ids],p)
            for i,g in enumerate(grad(y[ids],score,p,state)):
                m[i]=.9*m[i]+.1*g
                v[i]=.999*v[i]+.001*g*g
                p[i]-=.005*(m[i]/(1-.9**t))/(1e-8+np.sqrt(v[i]/(1-.999**t)))
    return dict(mu=mu.tolist(),sd=sd.tolist(),params=[a.tolist() for a in p],seed=seed)
def encoded(x,model):
    return fwd((x-np.array(model['mu']))/model['sd'],[np.array(a) for a in model['params']])
def calibrate(score,y):
    f=LogisticRegression(C=100,max_iter=1000,tol=1e-9).fit(score.reshape(-1,1),y)
    return [float(f.coef_[0,0]),float(f.intercept_[0])]
def probability(score,model):
    a,b=model['cal']
    return expit(a*score+b)
def decide(prob,threshold):
    return np.asarray(prob)>=threshold
def rule(x,margin):
    y,w,age,missing,speed,d,_,_=x[:,-1].T
    near=-2.35-w*((d+5.3)/speed+age)
    far=2.35-w*((d+1.1)/speed+age)
    return (y>=near-margin)&(y<=far+margin)&(y>-30)
def select(y,predictions):
    # Weight a false alarm half as heavily as a miss. First minimum breaks ties.
    def cost(z):return float(np.mean((~z&(y==1))+.5*(z&(y==0))))
    costs=[cost(q) for q in predictions]
    return int(np.argmin(costs))
def train(x,y,xv,yv):
    out=[]
    for seed in (17,29,47):
        net=fit(x,y,seed)
        s=encoded(xv,net)[0]
        net['cal']=calibrate(s,yv)
        p=probability(s,net)
        th=np.linspace(.1,.9,17)
        net['threshold']=float(th[select(yv,[decide(p,t) for t in th])])
        out.append((float(brier_score_loss(yv,p)),net))
    net=min(out,key=lambda a:a[0])[1].copy()
    net['seed_validation_brier']=[q[0] for q in out]
    margins=np.linspace(0,3.2,17)
    net['margin']=float(margins[select(yv,[rule(xv,m) for m in margins])])
    return net
def metrics(y,probs,raw):
    ece=sum(np.abs((y[mask]-probs[mask]).sum()) for mask in [np.minimum((probs*10).astype(int),9)==i for i in range(10)])/len(y)
    return dict(brier=brier_score_loss(y,probs),ap=average_precision_score(y,probs),ece=ece,
                precision=precision_score(y,raw,zero_division=0),recall=recall_score(y,raw,zero_division=0))
def baselines(x,y,xv,yv,xt,yt):
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    out={}
    for name,transform in [('logistic',lambda a:a.reshape(len(a),-1)),('last_logistic',lambda a:a[:,-1])]:
        clf=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1200,tol=1e-7))
        clf.fit(transform(x),y)
        pv=clf.predict_proba(transform(xv))[:,1]
        p=clf.predict_proba(transform(xt))[:,1]
        grid=np.linspace(.1,.9,17)
        th=grid[select(yv,[pv>=t for t in grid])]
        out[name]=metrics(yt,p,p>=th)
    return out
