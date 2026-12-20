import numpy as np, math, csv, os, shutil, re, zipfile
from scipy import ndimage as ND
from place import *
import contourpy
nets=open('nets.txt').read().split('\n')
T=[];V=[]
for l in open('out.txt'):
    a=l.split()
    if a[0]=='T': T.append((nets[int(a[1])],int(a[2]),*map(float,a[3:8])))
    else: V.append((nets[int(a[1])],float(a[2]),float(a[3])))
for x1,y1,x2,y2,_ in FAN: V.append(('GND',x2,y2));T.append(('GND',0,x1,y1,x2,y2,.3))
# ---------- exact geometry: every object = list of capsules or a rect ----------
def segd(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1;l=dx*dx+dy*dy;t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/l)) if l else 0
    return math.hypot(px-x1-t*dx,py-y1-t*dy)
def segseg(a,b):
    def o(p,q,r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    p1,p2,p3,p4=a[:2],a[2:],b[:2],b[2:]
    if o(p1,p2,p3)*o(p1,p2,p4)<0 and o(p3,p4,p1)*o(p3,p4,p2)<0: return 0
    return min(segd(*p1,*b),segd(*p2,*b),segd(*p3,*a),segd(*p4,*a))
def segrect(s,r):
    x0,y0,x1,y1=r
    if any(x0<=x<=x1 and y0<=y<=y1 for x,y in(s[:2],s[2:])): return 0
    return min(segseg(s,e) for e in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)))
def dist(a,b):
    if a[0]=='R' and b[0]=='R':
        p,q=a[1],b[1];return math.hypot(max(0,p[0]-q[2],q[0]-p[2]),max(0,p[1]-q[3],q[1]-p[3]))
    if a[0]=='R': a,b=b,a
    if b[0]=='R': return segrect(a[1],b[1])-a[2]
    return segseg(a[1],b[1])-a[2]-b[2]
def padshape(p):
    if p['round']: return('C',(p['x'],p['y'],p['x'],p['y']),p['w']/2)
    return('R',(p['x']-p['w']/2,p['y']-p['h']/2,p['x']+p['w']/2,p['y']+p['h']/2))
def objs():
    O=[]
    for i,p in enumerate(pads): O.append((p['net'],(0,1) if p['drill'] else (0,),padshape(p),f"{p['ref']}.{p['pin']}"))
    for n,l,x1,y1,x2,y2,w in T: O.append((n,(l,),('C',(x1,y1,x2,y2),w/2),'trk'))
    for n,x,y in V: O.append((n,(0,1),('C',(x,y,x,y),.3),'via'))
    return O
def bb(s): 
    if s[0]=='R': return s[1]
    a=s[1];r=s[2];return(min(a[0],a[2])-r,min(a[1],a[3])-r,max(a[0],a[2])+r,max(a[1],a[3])+r)
# ---------- ground pour on a 0.05 mm field ----------
g=.05;nx,ny=int(round(W/g))+1,int(round(H/g))+1
XX,YY=np.meshgrid(np.arange(nx)*g,np.arange(ny)*g)
def paint(shape,grow,arr,val=True):
    b=bb(shape);i0,i1=max(0,int((b[0]-grow)/g)),min(nx,int((b[2]+grow)/g)+2);j0,j1=max(0,int((b[1]-grow)/g)),min(ny,int((b[3]+grow)/g)+2)
    X,Y=XX[j0:j1,i0:i1],YY[j0:j1,i0:i1]
    if shape[0]=='R':
        r=shape[1];d=np.hypot(np.maximum(0,np.maximum(r[0]-X,X-r[2])),np.maximum(0,np.maximum(r[1]-Y,Y-r[3])))
    else:
        x1,y1,x2,y2=shape[1];dx,dy=x2-x1,y2-y1;l=dx*dx+dy*dy;t=np.clip(((X-x1)*dx+(Y-y1)*dy)/l,0,1) if l else 0
        d=np.hypot(X-x1-t*dx,Y-y1-t*dy)-shape[2]
    s=arr[j0:j1,i0:i1];s[d<grow]=val
SOLID={'U2','U1'}
def pour():
    out=[]
    for l in(0,1):
        bad=np.zeros((ny,nx),bool)
        m=.45;bad[(XX<m)|(YY<m)|(XX>W-m)|(YY>H-m)]=1
        bad[(XX>KEEP[0]-.1)&(YY>KEEP[1]-.1)&(YY<KEEP[3]+.1)]=1
        for x,y,d in NPTH: paint(('C',(x,y,x,y),d/2),.35,bad)
        ring=np.zeros_like(bad);sp=np.zeros_like(bad)
        for p in pads:
            if p['net']=='GND' and p['ref'] not in SOLID and(l==0 or p['drill']):
                s=padshape(p);paint(s,.28,ring)
                w=.25 if min(p['w'],p['h'])<1.2 else .4
                if p['w']<.7 and p['ref']=='J3' or True:
                    paint(('C',(p['x']-p['w']/2-.5,p['y'],p['x']+p['w']/2+.5,p['y']),w),0,sp);paint(('C',(p['x'],p['y']-p['h']/2-.5,p['x'],p['y']+p['h']/2+.5),w),0,sp)
        bad|=ring&~sp
        for p in pads:
            if p['net']=='GND' and(l==0 or p['drill']): paint(padshape(p),-.02,bad,False)
        for n,ls,s,_ in objs():
            if n!='GND' and l in ls: paint(s,.25,bad)
        E=ND.distance_transform_edt(~bad)*g
        core=E>.13
        f=.13-ND.distance_transform_edt(~core)*g   # opened field, >0 = copper
        out.append(f)
    return out
def analyse(F):
    lab=[ND.label(f>0)[0] for f in F];par={}
    def find(a):
        par.setdefault(a,a)
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    at=lambda l,x,y:lab[l][int(round(y/g)),int(round(x/g))]
    touch={}
    for i,p in enumerate(pads):
        if p['net']!='GND': continue
        for l in((0,1) if p['drill'] else (0,)):
            j0,j1=int((p['y']-p['h']/2)/g)+1,int((p['y']+p['h']/2)/g);i0,i1=int((p['x']-p['w']/2)/g)+1,int((p['x']+p['w']/2)/g)
            find(('p',i))
            for k in set(np.unique(lab[l][j0:j1,i0:i1]))-{0}:
                # must reach beyond the pad itself
                par[find((l,k))]=find(('p',i))
    for j,(n,x,y) in enumerate(V):
        if n=='GND':
            for l in(0,1):
                k=at(l,x,y)
                if k: par[find((l,k))]=find(('v',j))
    return lab,find
# stitching vias
def ok_via(x,y):
    s=('C',(x,y,x,y),.3)
    if x<1 or y<1 or x>W-1 or y>H-1 or(x>KEEP[0]-.5 and KEEP[1]-.5<y<KEEP[3]+.5): return False
    for n,ls,o,t in objs():
        b=bb(o)
        if b[0]-1>x or b[2]+1<x or b[1]-1>y or b[3]+1<y: continue
        d=dist(s,o)
        if t=='via' and d<.25: return False
        if n!='GND' and d<.22: return False
        if t not in('via','trk') and d<.12: return False
    return all(math.hypot(x-a,y-b)>c/2+.6 for a,b,c in NPTH)
ep=[p for p in pads if p['ref']=='U2' and p['pin']=='39'][0]
for i in(-1,0,1):
    for j in(-1,0,1):
        x,y=ep['x']+i*1.5,ep['y']+j*1.5
        s=('C',(x,y,x,y),.3)
        if all(dist(s,o)>=.21 for n,ls,o,t in objs() if n!='GND'): V.append(('GND',x,y))
F=pour()
for y in np.arange(2,H,4.5):
    for x in np.arange(2,W,4.5):
        best=None
        for dx,dy in sorted(((a*.5,b*.5) for a in range(-3,4) for b in range(-3,4)),key=lambda q:q[0]**2+q[1]**2):
            X,Y=x+dx,y+dy
            if 0<X<W and 0<Y<H and F[0][int(Y/g),int(X/g)]>0.1 and F[1][int(Y/g),int(X/g)]>0.1 and ok_via(X,Y): best=(X,Y);break
        if best: V.append(('GND',*best))
for rnd in range(6):
    F=pour();lab,find=analyse(F)
    groups={}
    for i,p in enumerate(pads):
        if p['net']=='GND': groups.setdefault(find(('p',i)),[]).append(f"{p['ref']}.{p['pin']}")
    if len(groups)==1: break
    main=max(groups,key=lambda k:len(groups[k]));print('round',rnd,[v for k,v in groups.items() if k!=main])
    for k,v in groups.items():
        if k==main: continue
        for nm in v:
            p=[q for q in pads if f"{q['ref']}.{q['pin']}"==nm][0];done=False
            for X,Y in sorted(((p['x']+a*.1,p['y']+b*.1) for a in range(-35,36) for b in range(-35,36)),key=lambda q:math.hypot(q[0]-p['x'],q[1]-p['y'])):
                X,Y=round(X,3),round(Y,3)
                if not(0<X<W and 0<Y<H) or F[1][int(Y/g),int(X/g)]<.1 or not ok_via(X,Y): continue
                tr=('C',(p['x'],p['y'],X,Y),.15)
                if all(n=='GND' or 0 not in ls or dist(tr,o)>=.2 for n,ls,o,t in objs()):
                    V.append(('GND',X,Y));T.append(('GND',0,p['x'],p['y'],X,Y,.3));done=True;break
            if done: break
print('ground groups',len(groups),'| ground vias',sum(v[0]=='GND' for v in V),'| signal vias',sum(v[0]!='GND' for v in V))
F=pour();lab,find=analyse(F)
main=find(('p',[i for i,p in enumerate(pads) if p['net']=='GND'][0]))
polys=[]
for l in(0,1):
    keep=np.zeros_like(F[l],bool)
    for r in range(1,lab[l].max()+1):
        if find((l,r))==main: keep|=lab[l]==r
    f=np.where(keep|(ND.binary_dilation(keep,iterations=2)),F[l],-.05)
    cg=contourpy.contour_generator(XX[0],YY[:,0],np.pad(f[1:-1,1:-1],1,constant_values=-.1),fill_type='OuterOffset')
    pts,offs=cg.filled(0,10);pl=[]
    for p,o in zip(pts,offs):
        rings=[p[o[i]:o[i+1]] for i in range(len(o)-1)]
        def simp(r):
            from matplotlib.path import Path
            k=[0]
            for i in range(1,len(r)-1):
                a=r[k[-1]]
                if max(segd(*r[m],*a,*r[i+1]) for m in range(k[-1]+1,i+1))>.004 or i-k[-1]>60:k.append(i)
            return np.vstack([r[k],r[-1:]])
        pl.append([simp(r) for r in rings])
    polys.append(pl);print('layer',l,'pour pieces',len(pl),'area %.0f%%'%(100*keep.sum()*g*g/(W*H)))
# ---------- rule check, exact ----------
O=objs();mn=9;err=0
B=[bb(o[2]) for o in O]
for i in range(len(O)):
    for j in range(i):
        if O[i][0]==O[j][0] or not set(O[i][1])&set(O[j][1]): continue
        a,b=B[i],B[j]
        if a[0]>b[2]+.3 or b[0]>a[2]+.3 or a[1]>b[3]+.3 or b[1]>a[3]+.3: continue
        d=dist(O[i][2],O[j][2])
        same=O[i][3].split('.')[0]==O[j][3].split('.')[0] and '.' in O[i][3]
        if d<.1995: print('CLEARANCE',O[i],O[j],round(d,3));err+=1
        mn=min(mn,d)
pm=9
for l in(0,1):
    for pl in polys[l]:
        for r in pl:
            for x,y in r:
                for k,o in enumerate(O):
                    if o[0]=='GND' or l not in o[1]: continue
                    b=B[k]
                    if b[0]-.3>x or b[2]+.3<x or b[1]-.3>y or b[3]+.3<y: continue
                    pm=min(pm,dist(('C',(x,y,x,y),0),o[2]))
for i,o in enumerate(O):
    b=B[i]
    if o[3] in('trk','via') and(b[0]<.35 or b[1]<.35 or b[2]>W-.35 or b[3]>H-.35): print('EDGE',o);err+=1
    if o[3] in('trk','via') and b[2]>KEEP[0] and b[3]>KEEP[1] and b[1]<KEEP[3]: print('ANTENNA',o);err+=1
    for x,y,d in NPTH:
        if dist(('C',(x,y,x,y),d/2),o[2])<.2: print('NPTH',o,round(dist(('C',(x,y,x,y),d/2),o[2]),3));err+=1
for i in range(len(V)):
    for j in range(i):
        d=math.hypot(V[i][1]-V[j][1],V[i][2]-V[j][2])-.3
        if d<.25 and d>-.29: print('HOLES',V[i],V[j]);err+=1
par=list(range(len(O)))
def fd(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for i in range(len(O)):
    for j in range(i):
        if O[i][0]==O[j][0] and set(O[i][1])&set(O[j][1]) and dist(O[i][2],O[j][2])<=0: par[fd(i)]=fd(j)
for n in nets:
    if n!='GND' and len({fd(i) for i,o in enumerate(O) if o[0]==n})>1: print('OPEN',n);err+=1
print(f'rule check: {err} errors, tightest gap {mn:.3f} mm, pour gap {pm:.3f} mm')
assert err==0 and len(groups)==1 and pm>.2
import pickle;pickle.dump((T,V,polys),open('board.pkl','wb'))
