import pickle,os,math,csv,re,shutil,numpy as np
from place import *
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
T,V,polys=pickle.load(open('board.pkl','rb'))
out='gerber';shutil.rmtree(out,ignore_errors=True);os.makedirs(out)
c6=lambda v:str(int(round(v*1e6)))
class Ger:
    def __init__(s,fn,func): s.fn=fn;s.ap={};s.b=[];s.cur=None;s.func=func
    def a(s,k):
        if k not in s.ap:s.ap[k]=10+len(s.ap)
        if s.cur!=s.ap[k]:s.cur=s.ap[k];s.b.append(f'D{s.cur}*')
    def xy(s,x,y):return f'X{c6(x)}Y{c6(H-y)}'
    def flash(s,x,y,k):s.a(k);s.b.append(s.xy(x,y)+'D03*')
    def line(s,x1,y1,x2,y2,w):s.a(('C',w));s.b.append(s.xy(x1,y1)+'D02*');s.b.append(s.xy(x2,y2)+'D01*')
    def region(s,r,dark=True):
        s.b.append('%LPD*%' if dark else '%LPC*%');s.b.append('G36*');s.b.append(s.xy(*r[0])+'D02*')
        for q in r[1:]:s.b.append(s.xy(*q)+'D01*')
        if tuple(r[0])!=tuple(r[-1]):s.b.append(s.xy(*r[0])+'D01*')
        s.b.append('G37*');s.b.append('%LPD*%')
    def save(s):
        d=['%TF.GenerationSoftware,Claude,FranksRouter,1*%',f'%TF.FileFunction,{s.func}*%','%TF.Part,Single*%','%FSLAX46Y46*%','%MOMM*%','G01*','%LPD*%']
        for k,n in s.ap.items(): d.append(f'%ADD{n}C,{k[1]:.4f}*%' if k[0]=='C' else f'%ADD{n}{k[0]},{k[1]:.4f}X{k[2]:.4f}*%')
        open(f'{out}/{s.fn}','w').write('\n'.join(d+s.b+['M02*',''])) 
def ap(p,g=0):
    if p['round']:return('C',p['w']+2*g)
    if p['slot']:return('O',p['w']+2*g,p['h']+2*g)
    return('R',p['w']+2*g,p['h']+2*g)
for l,(fn,fu) in enumerate((('Franks-F_Cu.gtl','Copper,L1,Top'),('Franks-B_Cu.gbl','Copper,L2,Bot'))):
    G=Ger(fn,fu)
    for rings in sorted(polys[l],key=lambda r:-abs(np.ptp(r[0][:,0])*np.ptp(r[0][:,1]))):
        G.region([tuple(q) for q in rings[0]])
        for h in rings[1:]:G.region([tuple(q) for q in h],False)
    for n,la,x1,y1,x2,y2,w in T:
        if la==l:G.line(x1,y1,x2,y2,w)
    for n,x,y in V:G.flash(x,y,('C',.6))
    for p in pads:
        if l==0 or p['drill']:G.flash(p['x'],p['y'],ap(p))
    G.save()
for l,fn,fu in((0,'Franks-F_Mask.gts','Soldermask,Top'),(1,'Franks-B_Mask.gbs','Soldermask,Bot')):
    G=Ger(fn,fu)
    for p in pads:
        if l==0 or p['drill']:
            if p['ref']=='U2' and p['pin']=='39':G.flash(p['x'],p['y'],('R',4.0,4.0))
            else:G.flash(p['x'],p['y'],ap(p,.04))
    for x,y,d in NPTH:G.flash(x,y,('C',d+.1))
    G.save()
G=Ger('Franks-F_Paste.gtp','Paste,Top')
for p in pads:
    if p['drill'] or P[p['ref']]['pkg']=='SJ2':continue
    if p['ref']=='U2' and p['pin']=='39':
        for i in(-1,0,1):
            for j in(-1,0,1):G.flash(p['x']+i*1.2,p['y']+j*1.2,('R',.8,.8))
    else:G.flash(p['x'],p['y'],ap(p))
G.save()
# silkscreen
fp=FontProperties(family='DejaVu Sans',weight='bold')
def text(G,x,y,t,h,anchor='c',mirror=False,rotq=0):
    tp=TextPath((0,0),t,size=h/.73,prop=fp);b=tp.get_extents();w=b.width
    ox={'c':-w/2,'l':0,'r':-w}[anchor]-b.x0
    pl=tp.to_polygons(closed_only=True)
    def area(p):return .5*np.sum(p[:-1,0]*p[1:,1]-p[1:,0]*p[:-1,1])
    big=sorted(pl,key=lambda p:-abs(area(p)))
    s0=np.sign(area(big[0])) if big else 1
    for p in sorted(pl,key=lambda p:-abs(area(p))):
        q=[]
        for a,c in p:
            u,v=a+ox,-(c-h/2)
            if mirror:u=-u
            for _ in range(rotq):u,v=-v,u
            q.append((x+u,y+v))
        G.region(q,np.sign(area(p))==s0)
    return w
S=Ger('Franks-F_Silkscreen.gto','Legend,Top');occ=[]
padb=[rc(p['x'],p['y'],p['w']+.2,p['h']+.2) for p in pads]+[rc(x,y,.5,.5) for n,x,y in V]
padonly=padb[:len(pads)]+[rc(x,y,d+.3,d+.3) for x,y,d in NPTH]
hit=lambda b,l:any(b[0]<q[2] and q[0]<b[2] and b[1]<q[3] and q[1]<b[3] for q in l)
def lab(x,y,t,h=1.0,a='c'):
    w=TextPath((0,0),t,size=h/.73,prop=fp).get_extents().width
    x0={'c':x-w/2,'l':x,'r':x-w}[a];b=(x0-.05,y-h/2-.05,x0+w+.05,y+h/2+.05)
    if hit(b,padonly) or hit(b,occ):print('silk clash',t)
    occ.append(b);text(S,x,y,t,h,a)
def box(b,w=.15):
    for a in((b[0],b[1],b[2],b[1]),(b[2],b[1],b[2],b[3]),(b[2],b[3],b[0],b[3]),(b[0],b[3],b[0],b[1])):
        # break lines where they would cross pads
        n=max(1,int(math.hypot(a[2]-a[0],a[3]-a[1])/.1));st=None
        pts=[(a[0]+(a[2]-a[0])*i/n,a[1]+(a[3]-a[1])*i/n) for i in range(n+1)]
        for i,q in enumerate(pts+[None]):
            good=q and not hit(rc(q[0],q[1],w+.1,w+.1),padonly) and .2<q[0]<W-.2 and .2<q[1]<H-.2
            if good and st is None:st=q
            if not good and st is not None:
                e=pts[i-1]
                if e!=st:S.line(*st,*e,w)
                st=None
lab(10.5,3.2,'FRANKS rev A',1.5);lab(10.5,5.6,'W7MIS  2026-12',1.0)
lab(20.66,12.1,'+12V',1.2);lab(25.74,12.1,'GND',1.2)
lab(23.4,18.6,'S = fitted    X = swap',.9)
lab(23.4,25,'7-8 loop: R13',.9)
lab(15.6,29,'RADIO',1.1) if False else None
lab(6,46.5,'TO PG-5G',1.1)
lab(39,50.3,'RESET',1.0);lab(48.2,50.3,'BOOT',1.0)
for i,t in enumerate(('PWR','LINK','BT','RX','TX','FAULT')):lab(56+4.6*i,57.0,t,.8)
lab(27.05,49.1,'USB',.8) if False else None
lab(85.6,42.6,'KISS OFF',.8)
for r in pos:
    if P[r]['pkg'] in('SOIC-16','IND-6x6','CAP-D10','TB-5.08-2P','SOT-23-6','SOT-23','SMA','SMB','SW-5.1','USBC-16P'):
        box(body(r))
box((74-4.5+0,19.25,89,38.75)) if False else None
def dot(r,pin):
    q=[p for p in pads if p['ref']==r and p['pin']==pin][0];cx=pos[r][0];cy=pos[r][1]
    for ux,uy in((-1,0),(0,-1),(0,1),(1,0)):
        x,y=q['x']+ux*(q['w']/2+.45),q['y']+uy*(q['h']/2+.45)
        if not hit(rc(x,y,.5,.5),padonly):S.flash(x,y,('C',.4));occ.append(rc(x,y,.5,.5));return
for r in('U1','U3','U4','D4','U2'):dot(r,'1')
for r in('D2','D3')+tuple(f'LED{i}' for i in range(1,7)):   # bar at cathode, pad 2
    q=[p for p in pads if p['ref']==r and p['pin']=='2'][0];x=q['x']+q['w']/2+.25
    S.line(x,q['y']-.5,x,q['y']+.5,.2);occ.append(rc(x,q['y'],.3,1.2))
q=[p for p in pads if p['ref']=='C1' and p['pin']=='1'][0];lab(q['x']-1.6,q['y']-2.4,'+',1.2)
skipped=[]
for r in pos:
    if r.startswith('LED'):continue
    b=court(r);h=.8;w=TextPath((0,0),r,size=h/.73,prop=fp).get_extents().width
    cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;done=False
    c=[(cx,b[1]-.4),(cx,b[3]+.4),(b[0]-w/2-.1,cy),(b[2]+w/2+.1,cy),(cx,cy)]
    if r in('J1','J2','J3','U2','U3','U4','C1','L1','SW1','SW2','U1'):c=[(cx,cy)]+c
    for x,y in c+[(cx+dx,cy+dy) for dx in(-2,-1,1,2) for dy in(-2,-1.5,1.5,2)]:
        q=rc(x,y,w+.1,h+.1)
        if q[0]<.3 or q[1]<.3 or q[2]>W-.3 or q[3]>H-.3 or hit(q,padonly) or hit(q,occ):continue
        text(S,x,y,r,h);occ.append(q);done=True;break
    if not done:skipped.append(r)
S.save();print('no room for label:',skipped)
B=Ger('Franks-B_Silkscreen.gbo','Legend,Bot')
for i,(t,h) in enumerate((('FRANKS rev A   Kenwood TM-D710GA COM bridge',1.6),('DB9 to PG-5G cable, NO null modem',1.3),('2 = from radio   3 = to radio   5 = GND   7-8 looped',1.3),('No data? Move R9,R10 (S) to R11,R12 (X)',1.3),('Remove R13 before fitting R15 or R17',1.3),('12 V in: fuse 1 A at the battery end too',1.3),('JP5 closed = auto KISS off',1.3),('Franks Dual firmware: JP6 closed = Android, open = iPhone',1.3))):
    text(B,52,13+i*3.6,t,h,'c',True)
B.save()
E_=Ger('Franks-Edge_Cuts.gm1','Profile,NP')
for a in((0,0,W,0),(W,0,W,H),(W,H,0,H),(0,H,0,0)):E_.line(*a,.1)
E_.save()
def drill(fn,items):
    d={}
    for x,y,dm,s,v in items:d.setdefault(round(dm,3),[]).append((x,y,s,v))
    L=['M48','METRIC,TZ','FMAT,2']+[f'T{i+1}C{k:.3f}' for i,k in enumerate(sorted(d))]+['%','G90','G05']
    for i,k in enumerate(sorted(d)):
        L.append(f'T{i+1}')
        for x,y,s,v in d[k]:
            if s:
                a=(s-k)/2;L.append(f'X{x:.3f}Y{H-y+a:.3f}G85X{x:.3f}Y{H-y-a:.3f}')
            else:L.append(f'X{x:.3f}Y{H-y:.3f}')
    open(f'{out}/{fn}','w').write('\n'.join(L+['M30','']))
drill('Franks-PTH.drl',[(x,y,.3,0,0) for n,x,y in V]+[(p['x'],p['y'],p['drill'],p['slot'],1) for p in pads if p['drill']])
drill('Franks-NPTH.drl',[(x,y,d,0,0) for x,y,d in NPTH])
# placement file. Angle = counter-clockwise, as JLCPCB uses it
with open('Franks_CPL_JLCPCB.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for r,(x,y,q) in pos.items():
        if not P[r]['fit'] or r=='J2':
            if r!='J2':continue
            x,y=8.6,29
        a=(-90*q)%360
        if r in('D2','D3') or r.startswith('LED'):a=(a+180)%360  # JLCPCB library has the cathode on the left
        # checked against JLCPCB's own preview 2026-12-16
        if r in('U3','U4','D4'):a=(a+270)%360
        if r in('Q1','Q2','U1'):a=(a+180)%360
        if r=='U2':a=180;x-=.775   # their centre is the middle of the pads
        if r=='J3':y-=1.46
        w.writerow([r,f'{x:.3f}mm',f'{H-y:.3f}mm','Top',a])
