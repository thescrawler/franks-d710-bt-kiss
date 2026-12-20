import sys;sys.path.insert(0,'../pcb')
import numpy as np
from case import *
import place
B,L=bottom(),lid()
parts={}   # x0,y0,x1,y1,z0,z1 worst case sizes, board coords
Hh={'R0603':.6,'C0603':1,'LED0603':.9,'C0805':1.4,'C1206':1.9,'C1210':2.8,'F1206':1.2,'SMA':2.5,'SMB':2.6,'SOIC-16':1.8,'SOT-23-6':1.5,'SOT-23':1.3,'SW-5.1':1.6,'IND-6x6':4.7,'CAP-D10':11}
for r in place.pos:
    if not place.P[r]['fit']:continue
    b=place.body(r);g=place.P[r]['pkg']
    h={'J1':14.3,'J2':12.9,'J3':3.5,'U2':3.4}.get(r) or Hh[g]
    if r in('J2',): b=(0,29-15.6,12,29+15.6)
    parts[r]=(b[0]-.1,b[1]-.1,b[2]+.1,b[3]+.1,0,h)
for q in place.pads: parts[f"pad_{q['ref']}_{q['pin']}_{q['x']}"]=(q['x']-q['w']/2,q['y']-q['h']/2,q['x']+q['w']/2,q['y']+q['h']/2,0,.4) if not q['drill'] else (q['x']-q['w']/2,q['y']-q['h']/2,q['x']+q['w']/2,q['y']+q['h']/2,-BT-3.5,.5)
parts['board']=(-.2,-.2,95.2,58.2,-BT,0)
parts['flange']=(-1.5,29-15.6,0,29+15.6,-1.5,13.2);parts['jackscrews+shell']=(-8,29-15.6,0,29+15.6,0,12.6)
parts['usb shell']=(22.4,51,31.7,58.8,0,3.5);parts['usb plug']=(27.05-6.2,58.6,27.05+6.2,75,-1.9,5.1)
for i,(x,y) in enumerate(HOLES): parts[f'screw head {i}']=(x-2.8,y-2.8,x+2.8,y+2.8,0,2.5)
def hit(F,b,n=.2):
    x=np.arange(b[0],b[2]+1e-6,min(n,(b[2]-b[0])/4));y=np.arange(b[1],b[3]+1e-6,min(n,(b[3]-b[1])/4));G=np.array(np.meshgrid(x,BH-y)).reshape(2,-1).T
    return [round(z,2) for z in np.linspace(b[4]+.02,b[5]-.02,12) if solid(F,G,z).any()]
bad=0
for n,b in parts.items():
    for nm,F in(('bottom',B),('lid',L)):
        h=hit(F,b)
        if h: bad+=1;print('HIT',n,nm,h)
    if n not in('usb plug',) and hit(B,(*b[:4],b[4],30 if b[4]<30 else 31)): print('cannot drop in:',n);bad+=1
print('parts checked',len(parts),'problems',bad)
G=np.array(np.meshgrid(np.arange(-3.2,98.3,.1),np.arange(-3.2,61.3,.1))).reshape(2,-1).T
o=0
for z in np.arange(Z0+.05,Z1,.1): 
    k=(solid(B,G,z)&solid(L,G,z)).sum();o+=k
    if k:print('halves overlap z',round(z,2),k)
print('halves overlap cells',o)
for z in(3.2,):
    b_=solid(B,G,z);l_=solid(L,G,z)
    # lift lid 2 mm: the bumps must hit the wall
    print('catch cells when lid lifted 1 mm:',sum((solid(B,G,zz)&solid(L,G,zz-1)).sum() for zz in np.arange(3,6,.1)))
for n,y,z in(('term',-1.8,5),):print('term open',not solid(B,np.array([[20.66,BH-y]]),z).any())
