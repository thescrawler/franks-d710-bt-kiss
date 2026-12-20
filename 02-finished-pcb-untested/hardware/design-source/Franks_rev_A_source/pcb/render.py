import numpy as np, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,PathPatch
from matplotlib.transforms import Affine2D
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.colors import to_rgb
from PIL import Image
from place import *
a,e=math.radians(27),math.radians(42)
ca,sa,ce,se=math.cos(a),math.sin(a),math.cos(e),math.sin(e)
def pr(x,y,z):
    Y=H-y;return (x*ca-Y*sa,(x*sa+Y*ca)*se+z*ce)
def dep(x,y): return x*sa+(H-y)*ca
fig=plt.figure(figsize=(13,9.2),facecolor='#f3f5f6');ax=fig.add_axes([0,0,1,1]);ax.axis('off');ax.set_aspect('equal')
Z=[10]
def poly(pts,c,ec=None,lw=.5,al=1):
    Z[0]+=1;ax.add_patch(Polygon([pr(*p) for p in pts],fc=c,ec=ec or c,lw=lw,zorder=Z[0],alpha=al,joinstyle='round'))
sh=lambda c,k:tuple(min(1,v*k) for v in to_rgb(c))
def box(x0,y0,x1,y1,z0,z1,c,ec=None):
    ed=ec or sh(c,.55)
    poly([(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],sh(c,.62),ed)
    poly([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],sh(c,.8),ed)
    poly([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],c,ed)
def cyl(cx,cy,r,z0,z1,c,top=None):
    t=np.linspace(0,2*np.pi,60);n=14
    P_=[pr(cx+r*math.cos(q),cy+r*math.sin(q),0)[0] for q in t];i,j=int(np.argmin(P_)),int(np.argmax(P_))
    idx=[];k=i
    front=[q for q in range(60) if True]
    # visible wall, in strips for shading
    for q in range(59):
        m=(t[q]+t[q+1])/2;nx,ny=math.cos(m),math.sin(m)
        if nx*(-sa)+ny*(ca)<=0:continue
        k=.6+.45*max(0,(nx*.25+ny*.95));p=[(cx+r*math.cos(v),cy+r*math.sin(v)) for v in(t[q],t[q+1])]
        poly([(*p[0],z0),(*p[1],z0),(*p[1],z1),(*p[0],z1)],sh(c,k),sh(c,k))
    poly([(cx+r*math.cos(q),cy+r*math.sin(q),z1) for q in t],top or c,sh(c,.6))
fp=FontProperties(family='DejaVu Sans',weight='bold')
def txt(s,cx,cy,z,h,c,rot=0):
    tp=TextPath((0,0),s,size=h/.73,prop=fp);b=tp.get_extents()
    v=tp.vertices-[b.x0+b.width/2,b.y0+b.height/2]
    for _ in range(rot):v=np.c_[-v[:,1],v[:,0]]
    v=np.array([pr(cx+p[0],cy-p[1],z) for p in v]);Z[0]+=1
    from matplotlib.path import Path
    ax.add_patch(PathPatch(Path(v,tp.codes),fc=c,ec='none',zorder=Z[0]))
# shadow + board
o=pr(0,0,0)
for k in range(8): poly([(-1-k*.5+2,-1+3,-8),(W+3+k*.5,2,-8),(W+3+k*.5,H+4+k*.4,-8),(1-k*.5,H+4+k*.4,-8)],'#000',al=.018)
poly([(0,0,-1.6),(0,H,-1.6),(0,H,0),(0,0,0)],'#8a7a45');poly([(0,H,-1.6),(W,H,-1.6),(W,H,0),(0,H,0)],'#b09c5c')
im=np.asarray(Image.open('side0.png').resize((2850,1740),Image.LANCZOS));Z[0]+=1
p0,px,py=np.array(pr(0,0,0)),np.array(pr(W,0,0)),np.array(pr(0,H,0))
M=np.array([[(px-p0)[0]/W,(py-p0)[0]/H,p0[0]],[(px-p0)[1]/W,(py-p0)[1]/H,p0[1]],[0,0,1]])
ax.imshow(im,extent=[0,W,H,0],transform=Affine2D(M)+ax.transData,zorder=Z[0],interpolation='antialiased')
K='#26282b';M_='#c9ced3'
items=[]
def two_(r):
    x0,y0,x1,y1=body(r);g=P[r]['pkg'];hz=(x1-x0)>(y1-y0)
    h={'R0603':.5,'C0603':.8,'LED0603':.7,'C0805':1.2,'C1206':1.5,'C1210':2.2,'F1206':.8,'SMA':2.2,'SMB':2.3}[g]
    col={'R':'#202326','C':'#b58a5a','F':'#e9ebe6','D':K,'L':'#eef2e6'}[r[0]]
    def f():
        if g in('SMA','SMB'):
            box(x0-.5,(y0+y1)/2-.75,x1+.5,(y0+y1)/2+.75,0,.5,M_);box(x0,y0,x1,y1,.2,h,K)
            if g=='SMA': poly([(x1-.9,y0,h),(x1-.4,y0,h),(x1-.4,y1,h),(x1-.9,y1,h)],'#d8dcdf')
            return
        box(x0,y0,x1,y1,0,h,M_);t=.35 if h<1 else .5
        if hz: box(x0+t,y0,x1-t,y1,0,h+.02,col)
        else: box(x0,y0+t,x1,y1-t,0,h+.02,col)
        if r.startswith('LED'):
            c={'LED6':'#ff5a4d'}.get(r,'#62f08a');cx,cy=(x0+x1)/2,(y0+y1)/2
            for k in(1.6,1.1,.6): poly([(cx+k*math.cos(q),cy+k*math.sin(q),h+.05) for q in np.linspace(0,6.28,30)],c,al=.28 if r!='LED6' else .12)
    return f
def soic(r,lab):
    x0,y0,x1,y1=body(r)
    def f():
        for q in pads:
            if q['ref']==r: box(q['x']-q['w']/2+.2,q['y']-.2,q['x']+q['w']/2-.2,q['y']+.2,0,.35,M_)
        h=1.5 if len([1 for q in pads if q['ref']==r])>6 else 1.1
        box(x0,y0,x1,y1,.15,h,K);
        if h>1.2: txt(lab,(x0+x1)/2,(y0+y1)/2,h,1.05,'#aab0b5',1);poly([(x0+.7+.3*math.cos(q),y0+.7+.3*math.sin(q),h) for q in np.linspace(0,6.28,20)],'#55595e')
    return f
for r in pos:
    cx,cy,_=pos[r];g=P[r]['pkg']
    if not P[r]['fit']:continue
    b=body(r);d=dep((b[0]+b[2])/2,(b[1]+b[3])/2)
    if g in('R0603','C0603','LED0603','C0805','C1206','C1210','F1206','SMA','SMB'):f=two_(r)
    elif g=='SOIC-16' or g.startswith('SOT'):f=soic(r,{'U3':'SP3232','U4':'CH340C'}.get(r,''))
    elif r=='C1':
        def f(cx=cx,cy=cy):
            box(cx-5.15,cy-5.15,cx+5.15,cy+5.15,0,1.2,K);cyl(cx,cy,5,1.2,10.2,'#d5dade','#e4e8eb')
            poly([(cx+5*math.cos(q),cy+5*math.sin(q),10.22) for q in np.linspace(-.85,.85,20)],'#33373b')
            txt('100',cx-1,cy-1,10.25,1.7,'#33373b');txt('63V',cx-1,cy+1.6,10.25,1.5,'#33373b')
    elif r=='L1':
        def f(b=b): box(*b,0,4.5,'#4a4e52');txt('220',(b[0]+b[2])/2,(b[1]+b[3])/2,4.5,1.7,'#e8eaec')
    elif r in('SW1','SW2'):
        def f(b=b,cx=cx,cy=cy):
            for s in(-1,1):
                for t in(-1.85,1.85):box(cx+s*2.9-.45,cy+t-.35,cx+s*2.9+.45,cy+t+.35,0,.3,M_)
            box(*b,.1,1.1,'#c4c9ce');cyl(cx,cy,1.5,1.1,1.6,'#2b2d30')
    elif r=='J1':
        def f(b=b):
            box(*b,0,10.5,'#2f9e57');box(b[0],b[1]+1.6,b[2],b[3]-1.6,10.5,14.07,'#35ad60')
            for x in(20.66,25.74):cyl(x,6,1.9,14.07,14.1,'#b9bfc4');poly([(x-1.5,5.75,14.2),(x+1.5,5.75,14.2),(x+1.5,6.25,14.2),(x-1.5,6.25,14.2)],'#5c6166')
    elif r=='J3':
        def f(cx=cx):
            box(cx-4.47,50.85,cx+4.47,58.35,0,3.2,'#ccd1d6')
            t=[];
            for c_,s0 in((-3.1,math.pi/2),(3.1,-math.pi/2)):
                t+=[(cx+c_+1.15*math.cos(q),58.36,1.6+1.15*math.sin(q)) for q in np.linspace(s0,s0+math.pi,14)]
            poly(t,'#24272a');box(cx-2.8,58.3,cx+2.8,58.37,1.35,1.85,'#4a4e52')
    elif r=='U2':
        def f():
            x0,x1=69.5,95;box(x0,20,x1,38,0,.8,'#1d2430');box(70.3,20.9,87.9,37.1,.8,3.1,'#cfd4d8');txt('ESP32-WROOM-32E',79.1,27.5,3.1,1.0,'#50565c');txt('Bluetooth',79.1,30.8,3.1,1.1,'#7a8086')
            y=21.2;pt=[(89.3,y)]
            for i in range(6): pt+=[(94,y),(94,y+1.35),(89.8,y+1.35),(89.8,y+2.7)];y+=2.7
            Z[0]+=1;q=np.array([pr(u,v,.85) for u,v in pt if v<37.4]);ax.plot(q[:,0],q[:,1],color='#c9a45a',lw=2.2,zorder=Z[0],solid_joinstyle='miter')
    elif r=='J2':
        def f():
            y=29;box(1,y-9.6,11.2,y+9.6,0,12.5,'#2b2d30');box(1,y-15.4,9.6,y-9.6,0,6,'#c2c7cc');box(1,y+9.6,9.6,y+15.4,0,6,'#c2c7cc')
            box(0,y-15.4,1,y+15.4,0,12.5,'#d4d9dd')
            D=[(-8.3,10.4),(8.3,10.4),(7.1,2.3),(-7.1,2.3)]   # wide row on top
            ring=lambda x,k:[(x,y+u*k,6.35+(v-6.35)*k) for u,v in D]
            R0,R1=ring(0,1),ring(-6,1)
            for i in((1,2),(2,3),(3,0),(0,1)):
                c={(0,1):'#dfe3e6',(1,2):'#b3b9be'}.get(i,'#9aa0a6');poly([R0[i[0]],R0[i[1]],R1[i[1]],R1[i[0]]],c,'#858b91')
            poly(R1,'#cfd4d8','#858b91');poly(ring(-6,.88),'#17191b')
            for n_,z in((5,7.8),(4,4.9)):
                for i in range(n_):
                    u=(i-(n_-1)/2)*2.77;poly([(-6.02,y+u+.5*math.cos(q),z+.5*math.sin(q)) for q in np.linspace(0,6.28,16)],'#e3bf6a')
            for s in(-12.5,12.5):
                t=np.linspace(0,2*math.pi,7)
                hx=[(y+s+2.4*math.cos(q),6.35+2.4*math.sin(q)) for q in t]
                for i in range(6):poly([(0,*hx[i]),(0,*hx[i+1]),(-5,*hx[i+1]),(-5,*hx[i])],'#b0b6bb','#858b91')
                poly([(-5,u,v) for u,v in hx],'#d9dde0','#858b91');poly([(-5.02,y+s+1.2*math.cos(q),6.35+1.2*math.sin(q)) for q in np.linspace(0,6.28,20)],'#24272a')
    items.append((d if r!='J2' else dep(0,29),f))
for d,f in sorted(items,key=lambda q:-q[0]):f()
# callouts
def call(t,s,p,dx,dy,ha='center'):
    u,v=pr(*p);Z[0]+=5;ax.plot([u,u+dx],[v,v+dy],color='#3c4a54',lw=1.1,zorder=900);ax.plot([u],[v],'o',ms=3.5,color='#3c4a54',zorder=901)
    off={'center':0,'left':1,'right':-1}[ha];up=1 if dy>=0 else -1
    y=v+dy+(1.2 if ha=='center' else 0)*up
    ax.text(u+dx+off,y+(0 if ha!='center' else 0),t,fontsize=12.5,weight='bold',color='#1b2a33',ha=ha,va='bottom' if ha!='center' or up>0 else 'top',zorder=902)
    ax.text(u+dx+off,y-(0.6 if ha!='center' else 0) if ha!='center' else (y-(-0) if 0 else y),'' ,fontsize=1)
    if ha!='center': ax.text(u+dx+off,y-.5,s,fontsize=10.5,color='#55636d',ha=ha,va='top',zorder=902)
call('12 V from the truck','screw terminal',(20.6,6,14.2),-13,9,'right')
call('To the radio','your PG-5G cable screws on here',(-5,41.5,8),-12,11,'right')
call('USB-C','loading firmware only',(27,58.4,1.6),-8,-12,'right')
call('RESET and BOOT buttons','',(48.2,54.2,1.6),3,-17,'left')
call('Status lights','',(74.4,55.4,.7),8,-10,'left')
call('ESP32','the Bluetooth brain',(88,24,2),8,16,'left')
call('12 V to 3.3 V supply','',(79.5,12,4.5),4,19,'left')
def dim(p,q,t,off):
    (x0,y0),(x1,y1)=pr(*p),pr(*q);ax.annotate('',(x0+off[0],y0+off[1]),(x1+off[0],y1+off[1]),arrowprops=dict(arrowstyle='<->',color='#b3261e',lw=1.5),zorder=950)
    ang=math.degrees(math.atan2(y1-y0,x1-x0));ax.text((x0+x1)/2+off[0]*1.0,(y0+y1)/2+off[1]-2.2,t,fontsize=14,weight='bold',color='#b3261e',ha='center',va='top',rotation=ang,rotation_mode='anchor',zorder=950)
dim((0,H,-1.6),(W,H,-1.6),'3.7 inches',(3,-25))
x0,y0=pr(W,H,-1.6);x1,y1=pr(W,0,-1.6)
ax.annotate('',(x0+4,y0-.5),(x1+4,y1-.5),arrowprops=dict(arrowstyle='<->',color='#b3261e',lw=1.5),zorder=950);ax.text((x0+x1)/2+6,(y0+y1)/2-1,'2.3 inches',fontsize=14,weight='bold',color='#b3261e',ha='left',va='center',zorder=950)
ax.set_xlim(-62,118);ax.set_ylim(-34,93.4)
ax.text(-58,87,'Franks rev A, assembled',fontsize=21,weight='bold',color='#1b2a33');ax.text(-58,82.5,'Illustration from the real part positions. Colors and fine detail are approximate.',fontsize=11,color='#55636d')
fig.savefig('/home/claude/Franks_rev_A_assembled.png',dpi=150,facecolor=fig.get_facecolor())
