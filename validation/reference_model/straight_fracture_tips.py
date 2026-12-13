"""Exact seed-connected threshold intervals of a straight piecewise-linear ridge."""
import numpy as np


def connected_interval(coordinates,damage,threshold,seed):
    x=np.asarray(coordinates,float);d=np.asarray(damage,float)
    if x.ndim!=1 or d.shape!=x.shape or len(x)<2 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(d)) or np.any(np.diff(x)<=0):
        raise ValueError('Require finite ordered ridge samples.')
    if not 0<threshold<1 or not x[0]<=seed<=x[-1]:raise ValueError('Invalid ridge threshold or seed.')
    intervals=[];plateaus=[]
    for lo,hi,left,right in zip(x[:-1],x[1:],d[:-1],d[1:]):
        if left==threshold and right==threshold:plateaus.append([float(lo),float(hi)])
        if left>=threshold and right>=threshold:a,b=lo,hi
        elif left<threshold and right<threshold:continue
        else:
            cross=lo+(threshold-left)/(right-left)*(hi-lo)
            a,b=(lo,cross) if left>=threshold else (cross,hi)
        if intervals and abs(intervals[-1][1]-a)<=16*np.finfo(float).eps*max(abs(a),abs(b),hi-lo):intervals[-1][1]=float(b)
        else:intervals.append([float(a),float(b)])
    selected=[v for v in intervals if v[0]<=seed<=v[1]]
    if len(selected)!=1:raise ValueError('Seed does not identify one threshold-connected ridge.')
    return dict(threshold=threshold,reference_interval=selected[0],all_reference_intervals=intervals,
                threshold_plateaus=plateaus,touches_domain_boundary=bool(selected[0][0]==x[0] or selected[0][1]==x[-1]))
