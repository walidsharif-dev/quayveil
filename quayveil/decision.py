import numpy as np
def accept(ms,cutoff,warn,lost=False,enabled=True):
    # Causal scheduling. The expiry is a whole multiple of the controller period.
    return np.asarray(enabled,dtype=bool)&np.isfinite(ms)&(np.asarray(ms)>=0)&(np.asarray(ms)<=cutoff)&np.asarray(warn,dtype=bool)&~np.asarray(lost,dtype=bool)
def reason(ms,cutoff,warn,lost,confident=True):
    if lost or not np.isfinite(ms) or ms<0: return 'missing'
    if ms>cutoff:return 'expired'
    if not confident:return 'uncertain'
    return 'accepted' if warn else 'low'
