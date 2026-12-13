"""Seed-connected threshold intervals and current arclength on a declared path.

A threshold interval is a damage diagnostic. Motion of its current endpoint
alone does not establish fracture growth. Missing crossings remain unavailable.
"""
import numpy as np
from scipy.optimize import brentq


def connected_interval(x,damage,seed,threshold):
    x=np.asarray(x,float);damage=np.asarray(damage,float)
    if x.ndim!=1 or len(x)<2 or damage.shape!=x.shape or not np.all(np.isfinite(x)) or not np.all(np.isfinite(damage)) or not np.all(np.diff(x)>0):
        raise ValueError('Require finite ordered path nodes and matching damage values.')
    if not 0<threshold<1 or not x[0]<seed<x[-1] or np.interp(seed,x,damage)<threshold:
        raise ValueError('Seed must lie inside the threshold component.')
    if seed not in x:
        i=np.searchsorted(x,seed);damage=np.insert(damage,i,np.interp(seed,x,damage));x=np.insert(x,i,seed)
    i=int(np.flatnonzero(x==seed)[0]);left=right=i
    while left>0 and damage[left-1]>=threshold:left-=1
    while right<len(x)-1 and damage[right+1]>=threshold:right+=1
    def root(a,b):return float(x[a]+(threshold-damage[a])*(x[b]-x[a])/(damage[b]-damage[a]))
    flat=[[float(x[j]),float(x[j+1])] for j in range(left,right) if damage[j]==damage[j+1]==threshold]
    return dict(left=None if left==0 else root(left-1,left),
                right=None if right==len(x)-1 else root(right,right+1),
                left_domain_truncated=left==0,right_domain_truncated=right==len(x)-1,
                threshold=float(threshold),flat_threshold_intervals=flat,
                threshold_topology_ambiguous=bool(flat))


def arclength(edges,tangent,left,right,order=16):
    if not edges[0]<=left<=right<=edges[-1]:raise ValueError('Arclength interval outside the path.')
    breaks=np.r_[left,np.asarray(edges)[(np.asarray(edges)>left)&(np.asarray(edges)<right)],right]
    z,w=np.polynomial.legendre.leggauss(order);total=0.
    for lo,hi in zip(breaks[:-1],breaks[1:]):
        total+=(hi-lo)/2*sum(weight*np.linalg.norm(tangent((lo+hi)/2+(hi-lo)/2*t)) for t,weight in zip(z,w))
    return float(total)


def behind_right_tip(edges,tangent,left,tip,distance):
    if distance<0:raise ValueError('Distance behind tip must be nonnegative.')
    available=arclength(edges,tangent,left,tip)
    if distance>available:return dict(available=False,requested_current_distance=float(distance),available_current_length=available)
    x=tip if distance==0 else brentq(lambda x:arclength(edges,tangent,x,tip)-distance,left,tip,xtol=1e-13)
    t=np.asarray(tangent(x),float);t/=np.linalg.norm(t)
    return dict(available=True,reference_x=float(x),requested_current_distance=float(distance),
                measured_current_distance=arclength(edges,tangent,x,tip),
                current_tangent=t.tolist(),current_normal=[float(-t[1]),float(t[0])])
