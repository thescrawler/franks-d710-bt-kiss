# Franks rev A snap case. mm. x as on the board, Y = 58 - board y, z = 0 is the TOP of the board.
import numpy as np, struct, math, sys
from scipy.spatial import Delaunay
from matplotlib.path import Path
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
BW,BH,BT=95.,58.,1.6
FEET=True
GAP,WALL,FLOOR,ROOF=.6,2.4,2.2,2.2
POST,SPLIT,TOP=5.5,8.0,15.0
Z0=-BT-POST-FLOOR; ZF=-BT-POST; Z1=TOP+ROOF
HOLES=[(17.5,15.2),(17.5,53.5),(90,4.5),(90,53.5)]
def R(x0,y0,x1,y1): return np.array([(x0,BH-y1),(x1,BH-y1),(x1,BH-y0),(x0,BH-y0)],float)   # board coords
def C(x,y,d,n=40):
    t=np.arange(n)/n*2*np.pi+np.pi/n; return np.c_[x+d/2*np.cos(t),BH-y+d/2*np.sin(t)]
def RR(o,r,n=10):
    x0,y0,x1,y1=-o,-o,BW+o,BH+o;P=[]
    for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        for k in range(n+1):
            t=math.radians(a+90*k/n);P.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return np.array(P)
FP=FontProperties(fname='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def text(s,x,y,cap,rot=0):
    p=TextPath((0,0),s,size=cap/.729,prop=FP);polys=[q[:-1] if np.allclose(q[0],q[-1]) else q for q in p.to_polygons(closed_only=True)]
    a=np.vstack(polys);c=(a.min(0)+a.max(0))/2;t=math.radians(rot);M=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]]);out=[]
    for q in polys:
        q=(q-c)@M.T+[x,BH-y];k=[0]
        for i in range(1,len(q)):
            if np.hypot(*(q[i]-q[k[-1]]))>.06:k.append(i)
        if np.hypot(*(q[k[-1]]-q[0]))<.06:k.pop()
        out.append(q[k])
    return out
# a feature is (add?, [polygons, even-odd], z0, z1)
TABS=[(5,11,0),(39,45,0),(78,84,0),(5,11,1),(82.2,86.9,1)]   # x0,x1, 0 = terminal side, 1 = USB side
def side(y0,y1,s): return (y0,y1) if s==0 else (BH-y1,BH-y0)
def opening(g):      # cuts through a wall, shared by both halves
    return [('db9',R(-9,29-16-g,1,29+16+g),-1.8,13.6),('usb',R(27.05-6.5-g,BH-1,27.05+6.5+g,BH+9),-2.4,5.6),('term',R(23.2-5.6-g,-9,23.2+5.6+g,1),.3,11.)]
OUT,INN=RR(GAP+WALL,3.0),RR(GAP,.6,3)
def bottom():
    o=GAP+WALL;FX,FY,FH=25.4,19.05,12.7      # four feet, 1 x 3/4 in, 1/2 in tall
    F=[(1,[OUT],Z0-FH,Z0),(0,[R(-o+FX,-9,BW+o-FX,BH+9)],Z0-FH-1,Z0),(0,[R(-9,-o+FY,BW+9,BH+o-FY)],Z0-FH-1,Z0)] if FEET else []
    F+=[(1,[OUT],Z0,SPLIT),(0,[INN],ZF,SPLIT+1),(0,[RR(GAP+1.2,1.8,5)],SPLIT-2.0,SPLIT+1)]
    for n,p,a,b in opening(0): F.append((0,[p],a,SPLIT+1))
    for x0,x1,s in TABS:
        a,b=side(-GAP-.95,-GAP+.2,s);F.append((0,[R(x0-.4,a,x1+.4,b)],2.1,4.05))
    for x,y in HOLES: F+=[(1,[C(x,y,7)],ZF-.1,-BT),(0,[C(x,y,2.6,24)],Z0+.8,0)]
    return F
def lid():
    F=[(1,[OUT],SPLIT,Z1),(0,[INN],SPLIT-9,TOP)]
    F.append((1,[RR(GAP+1.0,1.6,5),INN],SPLIT-1.8,SPLIT+.1))                       # alignment lip
    for n,p,a,b in opening(0): F.append((0,[p],SPLIT-3,b if n!='usb' else SPLIT))
    F.append((1,[R(27.05-6.25,BH+GAP,27.05+6.25,BH+GAP+WALL)],5.6,SPLIT+.1))        # closes the gap above the USB plug
    for x0,x1,s in TABS:
        a,b=side(0,1.6,s);F.append((1,[R(x0,a,x1,b)],2.0,TOP+.1))
        for za,zb,p in((2,2.3,.45),(2.3,2.6,.75),(2.6,2.9,1.05),(2.9,3.5,1.35),(3.5,3.7,1.05),(3.7,3.9,.7),(3.9,4.1,.35)):
            a,b=side(-p,.5,s);F.append((1,[R(x0+.2,a,x1-.2,b)],za,zb))
    F.append((1,[R(53.4,53.2,81.4,57.6)],1.6,TOP+.1))
    for i in range(6): F.append((0,[C(56+4.6*i,55.4,3.2,28)],0,Z1+1))
    for x in(39,48.2): F+=[(1,[C(x,54.2,6.4)],3.0,TOP+.1),(0,[C(x,54.2,3.6,28)],0,Z1+1)]
    F+=[(0,[R(BW+GAP+WALL-1.3,23,BW+9,35)],SPLIT-.5,SPLIT+1.4),(0,[R(60,BH+GAP+WALL-1.3,72,BH+9)],SPLIT-.5,SPLIT+1.4)]   # pry slots
    T=text('FRANKS',52,26,10)+text('+12V  GND',23.2,4.6,2.8)+text('RADIO',4.5,29,3.2,90)+text('USB',27.05,54.4,3.2)+text('RST',38.2,49.6,2.3)+text('BOOT',48.6,49.6,2.3)
    for i,w in enumerate(('PWR','LINK','BT','RX','TX','FAULT')):
        t=text(w,56+4.6*i,0,2.4,90);lo=min(q[:,1].min() for q in t);T+=[q+[0,BH-52.5-lo] for q in t]   # all start the same distance from the light
    F.append((0,T,Z1-.5,Z1+1));return F
def inpoly(polys,P):
    r=np.zeros(len(P),bool)
    for q in polys:
        lo,hi=q.min(0),q.max(0);m=((P>=lo)&(P<=hi)).all(1)
        if m.any(): r[m]^=Path(np.vstack([q,q[:1]]),closed=True).contains_points(P[m])
    return r
def solid(F,P,z):
    r=np.zeros(len(P),bool)
    for add,pl,a,b in F:
        if a<z<b:
            m=inpoly(pl,P);r=(r|m) if add else (r&~m)
    return r
def mesh(F):
    segs=[];seen=set()
    for _,pl,_,_ in F:
        for q in pl:
            k=np.round(q,4).tobytes()
            if k in seen:continue
            seen.add(k)
            for a,b in zip(q,np.roll(q,-1,0)): segs.append((*a,*b))
    S=np.round(np.array(segs),4);A,B=S[:,:2],S[:,2:];D=B-A;cuts=[[0.,1.] for _ in S];E=1e-6
    for i in range(len(S)):
        rx=A-A[i];den=D[i,0]*D[:,1]-D[i,1]*D[:,0];L=np.hypot(*D[i])
        with np.errstate(all='ignore'):
            t=(rx[:,0]*D[:,1]-rx[:,1]*D[:,0])/den;u=(rx[:,0]*D[i,1]-rx[:,1]*D[i,0])/den
        ok=(abs(den)>1e-9)&(t>-E)&(t<1+E)&(u>-E)&(u<1+E);cuts[i]+=list(np.clip(t[ok],0,1))
        for Q in(A,B):                                            # endpoints lying on this segment (covers collinear overlap)
            w=Q-A[i];d=abs(w[:,0]*D[i,1]-w[:,1]*D[i,0])/L;t=(w@D[i])/L**2;cuts[i]+=list(t[(d<2e-4)&(t>0)&(t<1)])
    V={};pts=[]
    def vid(p):
        kx,ky=round(p[0]*500),round(p[1]*500)
        for ax in(0,-1,1):
            for ay in(0,-1,1):
                if (kx+ax,ky+ay) in V and np.hypot(*(np.array(pts[V[kx+ax,ky+ay]])-p))<.0021:return V[kx+ax,ky+ay]
        V[kx,ky]=len(pts);pts.append(tuple(p));return V[kx,ky]
    Es=set()
    for i,c in enumerate(cuts):
        ids=[vid(A[i]+t*D[i]) for t in sorted(set(c))]
        for a,b in zip(ids,ids[1:]):
            if a!=b:Es.add((min(a,b),max(a,b)))
    for it in range(60):
        X=np.array(pts);T=Delaunay(X).simplices
        have=set(map(tuple,np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1)));miss=[e for e in Es if e not in have]
        if not miss:break
        for a,b in miss:
            Es.discard((a,b));m=len(pts);pts.append(tuple((X[a]+X[b])/2));Es|={(a,m),(b,m)}
    assert not miss,len(miss)
    u_,w_=X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]];ar=u_[:,0]*w_[:,1]-u_[:,1]*w_[:,0];T=T[abs(ar)>1e-9];ar=ar[abs(ar)>1e-9];T[ar<0]=T[ar<0][:,::-1]
    cen=X[T].mean(1);zs=sorted({round(v,4) for f in F for v in f[2:]});zs=[z for i,z in enumerate(zs)]
    fill=np.array([solid(F,cen,(a+b)/2) for a,b in zip(zs,zs[1:])])
    keep=[0]+[i for i in range(1,len(fill)) if (fill[i]!=fill[i-1]).any()];zz=[zs[i] for i in keep]+[zs[-1]];fill=fill[keep]
    nb={}
    for t,tr in enumerate(T):
        for a,b in((tr[0],tr[1]),(tr[1],tr[2]),(tr[2],tr[0])): nb[a,b]=t
    tri=[];n=len(X);v=lambda i,k:k*n+i
    pad=np.vstack([np.zeros(len(T),bool),fill,np.zeros(len(T),bool)])
    for k in range(len(zz)):
        lo,up=pad[k],pad[k+1]
        for t in np.where(lo&~up)[0]: tri.append([v(i,k) for i in T[t]])
        for t in np.where(up&~lo)[0]: tri.append([v(i,k) for i in T[t][::-1]])
    for (a,b),t in nb.items():
        o=nb.get((b,a),-1)
        for k in np.where(fill[:,t]&~(fill[:,o] if o>=0 else np.zeros(len(fill),bool)))[0]:
            tri+=[[v(a,k),v(b,k),v(b,k+1)],[v(a,k),v(b,k+1),v(a,k+1)]]
    P=np.vstack([np.c_[X,np.full(n,z)] for z in zz]);return P,np.array(tri)
def check(P,T,name):
    e=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);u,c=np.unique(np.sort(e,1),axis=0,return_counts=True)
    d,dc=np.unique(e,axis=0,return_counts=True)
    vol=np.einsum('ij,ij->i',P[T[:,0]],np.cross(P[T[:,1]],P[T[:,2]])).sum()/6
    print(name,'triangles',len(T),'open edges',(c%2).sum(),'non-manifold',(c>2).sum(),'volume cm3',round(vol/1000,1),'size',np.round(np.ptp(P[np.unique(T)],0),2),'in',np.round(np.ptp(P[np.unique(T)],0)/25.4,2))
    if (c>2).any(): print(P[u[c>2][:6]].round(3).tolist())
    # number of separate pieces
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    n=len(P);k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)));print('  pieces',len(np.unique(l[np.unique(T)])))
def stl(P,T,fn,flip=False):
    Q=P.copy()
    if flip: Q[:,1]*=-1;Q[:,2]*=-1      # turn over about x: a rotation, not a mirror
    Q-=Q[np.unique(T)].min(0);t=Q[T].astype('<f4');nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
    r=np.zeros(len(T),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]);r['n']=nn;r['v']=t
    open(fn,'wb').write(b'Franks rev A case, millimetres'.ljust(80)+struct.pack('<I',len(T))+r.tobytes())
if __name__=='__main__':
    B=bottom();L=lid();m={}
    for n,F in(('bottom',B),('lid',L)):
        m[n]=mesh(F);check(*m[n],n)
    stl(*m['bottom'],'Franks_case_bottom_with_feet.stl');stl(*m['lid'],'Franks_case_lid.stl',True);np.savez('m.npz',bp=m['bottom'][0],bt=m['bottom'][1],lp=m['lid'][0],lt=m['lid'][1])
