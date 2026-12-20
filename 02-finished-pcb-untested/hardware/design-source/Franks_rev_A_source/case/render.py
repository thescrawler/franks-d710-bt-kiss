import sys;sys.path.insert(0,'../pcb')
import numpy as np,ctypes,cv2
import case,place
from case import BH,BT
lib=ctypes.CDLL('./zb.so');m=np.load('m.npz')
def boxm(x0,y0,x1,y1,z0,z1):
    v=np.array([(x,BH-y,z) for z in(z0,z1) for x,y in((x0,y1),(x1,y1),(x1,y0),(x0,y0))],float)
    f=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)];return v[np.array(f)]
def cylm(x,y,r,z0,z1,n=40):
    t=np.arange(n+1)/n*2*np.pi;X=x+r*np.cos(t);Y=BH-y+r*np.sin(t);o=[]
    for i in range(n):
        a=(X[i],Y[i]);b=(X[i+1],Y[i+1]);o+=[((x,BH-y,z1),(*a,z1),(*b,z1)),((*a,z0),(*b,z0),(*b,z1)),((*a,z0),(*b,z1),(*a,z1))]
    return np.array(o,float)
def board():
    o=[(boxm(0,0,95,58,-BT,0),(38,122,62))];H=dict(R0603=.5,C0603=.8,LED0603=.7,C0805=1.2,C1206=1.5,C1210=2.2,F1206=.8,SMA=2.2,SMB=2.3)
    for r in place.pos:
        if not place.P[r]['fit']:continue
        b=place.body(r);g=place.P[r]['pkg']
        if r=='J1':o+=[(boxm(*b,0,14),(60,170,105))]+[(cylm(x,6,1.9,14,14.1),(200,205,210)) for x in(20.66,25.74)]
        elif r=='J2':
            o+=[(boxm(0,13.6,11.5,44.4,0,12.3),(45,47,50)),(boxm(-1,13.6,0,44.4,0,12.5),(205,210,214)),(boxm(-7,20.5,-1,37.5,2.2,10.5),(190,196,200))]
            o+=[(boxm(-6,y-2.4,-1,y+2.4,4,8.6),(160,166,172)) for y in(16.5,41.5)]
        elif r=='J3':o.append((boxm(22.6,51,31.5,58.5,0,3.2),(205,210,214)))
        elif r=='U2':o+=[(boxm(69.5,20,95,38,0,.8),(40,46,58)),(boxm(70.3,20.9,87.9,37.1,.8,3.1),(205,210,214))]
        elif r=='C1':o.append((cylm(54.5,7,5,0,10.2),(214,220,224)))
        elif r in('SW1','SW2'):o+=[(boxm(*b,0,1.1),(196,201,206)),(cylm(*place.pos[r][:2],1.5,1.1,1.6),(40,42,45))]
        else:o.append((boxm(*b,0,H.get(g,1.6 if g!='IND-6x6' else 4.5)),(235,70,60) if r=='LED6' else (90,230,130) if r.startswith('LED') else (62,65,70)))
    for x,y in case.HOLES:o.append((cylm(x,y,2.75,0,2),(190,195,200)))
    return o
def shot(objs,fn,yaw,pitch,W=1500,H=1100,ss=2,bg=(246,248,250)):
    y,p=np.radians([yaw,pitch]);f=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),-np.sin(p)]);r=np.array([np.cos(y),-np.sin(y),0]);u=np.cross(r,f)
    M=np.array([r,-u,f]);al=np.vstack([t.reshape(-1,3) for t,_ in objs])@M.T;lo,hi=al[:,:2].min(0),al[:,:2].max(0);w,h=W*ss,H*ss
    s=min(w*.92/(hi-lo)[0],h*.92/(hi-lo)[1]);off=np.array([w,h])/2-s*(lo+hi)/2;img=np.tile(np.array(bg,'f4'),(h*w,1)).reshape(h,w,3).copy();zb=np.full((h,w),1e9,'f4')
    Lg=-f*.6+np.array([-.35,-.1,.75]);Lg/=np.linalg.norm(Lg)
    for t,c in objs:
        n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);k=.42+.6*np.clip(n@Lg,0,1);col=(np.clip(np.array(c)[None]*k[:,None],0,255)).astype('f4')
        q=t@M.T;q[...,:2]=q[...,:2]*s+off;q=np.ascontiguousarray(q,'f4');col=np.ascontiguousarray(col)
        P=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float));lib.rast(len(q),P(q),P(col),w,h,P(img),P(zb))
    d=cv2.Laplacian(np.where(zb>1e8,400,zb).astype('f4'),cv2.CV_32F);img[abs(d)>.5]*=.6
    cv2.imwrite(fn,cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)[:,:,::-1])
bot=(m['bp'][m['bt']],(84,104,124));lid=(m['lp'][m['lt']],(232,150,60))
up=lambda o,z:(o[0]+[0,0,z],o[1])
if __name__=='__main__':
    b=board();shot([bot]+[up(x,22) for x in b]+[up(lid,52)],'r_explode.png',-28,28)
    shot([bot]+b+[lid],'r_closed.png',-28,42);shot([bot]+b+[lid],'r_top.png',0,89.9,1500,1000)
    shot([bot],'r_bottom.png',-28,50);F=lid[0].copy();F[...,1]=58-F[...,1];F[...,2]*=-1;shot([(F,lid[1])],'r_lidin.png',-28,45)
    shot([bot]+b+[lid],'r_back.png',150,30)
