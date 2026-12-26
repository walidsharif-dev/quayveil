"""Regenerate three vector figures with only the archived data and derived CSVs."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd
import numpy as np
from pathlib import Path
O=Path('artifacts')
m=pd.read_csv('data/test.csv.gz')
ink='#133040';teal='#00776c';rust='#ad502e';grid='#d9dfdf'
plt.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True,'svg.hashsalt':'QV1','axes.titlelocation':'left','axes.titleweight':'bold','axes.labelsize':10,'xtick.major.size':0,'ytick.major.size':0})
def save(name):
    plt.tight_layout(pad=.5)
    plt.savefig(O/(name+'.svg'),format='svg',metadata={'Date':None},transparent=True)
    plt.close()
z=(m.groupby('layout').E_success.mean()-m.groupby('layout').B_success.mean()).sort_values().to_numpy()*100
fig,ax=plt.subplots(figsize=(8,2.58))
ax.grid(axis='y',color=grid,lw=.6)
ax.bar(range(1,65),z,color=np.where(z>0,teal,rust),width=.78)
ax.axhline(0,c=ink,lw=.9)
ax.set_xlim(.2,65)
ax.set_xticks([1,8,16,24,32,40,48,56,64])
ax.set_ylabel('E minus B (percentage points)')
ax.set_xlabel('Layout, ordered by difference')
save('layout-effect')
df=pd.read_csv(O/'delay.csv')
fig,ax=plt.subplots(figsize=(8,2.8))
ax.grid(axis='y',color=grid,lw=.6)
ax.axhline(0,c=ink,lw=1)
for (speed,side),g in df.groupby(['speed','setback']):
    if speed=='observed':
        ax.fill_between(g.extra_ms,g.lo*100,g.hi*100,color=teal,alpha=.15)
        ax.plot(g.extra_ms,g.delta*100,color=teal,lw=2.5,label='Observed inputs')
    else:
        ax.plot(g.extra_ms,g.delta*100,color=rust if speed=='4.4' else ink,lw=1.35,ls='--' if side=='2.85' else '-',label=f'{speed} m/s, {side} m')
ax.set_xlim(0,1000)
ax.set_xlabel('Added reply delay (ms)')
ax.set_ylabel('Difference vs rule (pp)')
ax.legend(loc='center left',bbox_to_anchor=(1,.55),frameon=False,fontsize=9)
save('delay-effect')
fig,ax=plt.subplots(figsize=(8,2.8))
q=m.loc[m.E_warn & ~m.E_lost].copy()
q['slack']=(q.cutoff-q.E_ms)
ax.hist(q.slack,bins=np.arange(-450,1520,50),color=teal,alpha=.96,rwidth=.86)
for b in ax.patches:
    if b.get_x()<0:b.set_facecolor(rust)
ax.axvline(0,color=ink,lw=.9)
ax.set_ylabel('Delivered positive replies')
ax.set_xlabel('Braking cut-off less modelled delivery time (ms)')
ax.set_xlim(-400,1450)
ax.grid(axis='y',color=grid,lw=.6)
save('warning-margin')
