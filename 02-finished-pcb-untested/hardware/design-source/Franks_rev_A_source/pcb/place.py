import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from design import P
W,H=95.0,58.0
def two(d,w,h): return {'1':[(-d,0,w,h)],'2':[(d,0,w,h)]}
F={ # pin -> [(x,y,w,h[,drill[,slotlen]])] ; body (w,h)
'R0603':(two(.825,.8,.95),(1.6,.8)),'C0603':(two(.775,.9,.95),(1.6,.8)),'LED0603':(two(.7875,.875,.95),(1.6,.8)),
'C0805':(two(.95,1.0,1.45),(2,1.25)),'C1206':(two(1.475,1.15,1.8),(3.2,1.6)),'C1210':(two(1.475,1.15,2.7),(3.2,2.5)),
'F1206':(two(1.4,1.25,1.75),(3.2,1.6)),'SMA':(two(2.0,2.5,1.8),(4.3,2.6)),'SMB':(two(2.15,2.5,2.3),(4.4,3.6)),
'CAP-D10':(two(4.2,4.4,2.5),(10.5,10.5)),'IND-6x6':(two(2.3,2.0,5.7),(6.2,6.2)),
'SW-5.1':({'1':[(-3,-1.875,1,.75),(3,-1.875,1,.75)],'2':[(-3,1.875,1,.75),(3,1.875,1,.75)]},(5.1,5.1)),
'SOT-23':({'1':[(-.9375,-.95,1.475,.6)],'2':[(-.9375,.95,1.475,.6)],'3':[(.9375,0,1.475,.6)]},(1.4,2.9)),
'SOT-23-6':({str(i+1):[(-1.1375,-.95+.95*i,1.325,.6)] for i in range(3)}|{str(6-i):[(1.1375,-.95+.95*i,1.325,.6)] for i in range(3)},(1.6,2.9)),
'SOIC-16':({str(i+1):[(-2.475,-4.445+1.27*i,1.95,.6)] for i in range(8)}|{str(16-i):[(2.475,-4.445+1.27*i,1.95,.6)] for i in range(8)},(3.9,9.9)),
'SJ2':(two(.65,1.0,1.5),(2.4,1.6)),
'TB-5.08-2P':({'1':[(-2.54,0,2.8,2.8,1.5)],'2':[(2.54,0,2.8,2.8,1.5)]},(10.2,9.4)),
}
w={}
for i in range(14): w[str(i+1)]=[(-8.5,-8.255+1.27*i,2,.9)]
for i in range(10): w[str(i+15)]=[(-5.715+1.27*i,9.255,.9,2)]
for i in range(14): w[str(i+25)]=[(8.5,8.255-1.27*i,2,.9)]
w['39']=[(-1,-.755,5,5)]
F['WROOM-32E']=(w,(18,25.5))
d={'1':[(0,0,1.6,1.6,1.0)]}
for i in range(1,5): d[str(i+1)]=[(2.77*i,0,1.6,1.6,1.0)]
for i in range(4): d[str(i+6)]=[(1.385+2.77*i,2.84,1.6,1.6,1.0)]
d['SH']=[(-6.96,1.42,4,4,3.2),(18.04,1.42,4,4,3.2)]
F['DB9-M-RA']=(d,None)
y=-4.045
F['USBC-16P']=({'A4B9':[(-2.45,y,.6,1.45),(2.45,y,.6,1.45)],'A1B12':[(-3.25,y,.6,1.45),(3.25,y,.6,1.45)],'A5':[(-1.25,y,.3,1.45)],'B5':[(1.75,y,.3,1.45)],
 'A6B6':[(-.25,y,.3,1.45),(.75,y,.3,1.45)],'A7B7':[(.25,y,.3,1.45),(-.75,y,.3,1.45)],'A8':[(1.25,y,.3,1.45)],'B8':[(-1.75,y,.3,1.45)],
 'SH':[(-4.32,1.05,1,1.6,.6,1.2),(4.32,1.05,1,1.6,.6,1.2),(-4.32,-3.13,1,2.1,.6,1.7),(4.32,-3.13,1,2.1,.6,1.7)]},(8.94,7.3))
NPTH=[(27.05-2.89,54.5-2.6,.65),(27.05+2.89,54.5-2.6,.65)]
HOLES=[(17.5,15.2),(17.5,53.5),(90,4.5),(90,53.5)]
for hx,hy in HOLES: NPTH.append((hx,hy,3.2))
pos={'J2':(10.04,23.46,1),'J1':(23.2,6.0,0),'F1':(33.3,4,0),'D1':(34,9.5,0),'D2':(42,4,0),'D3':(42,9.5,0),'C1':(54.5,7,0),'C2':(64,3.5,0),'C3':(64,7.9,0),'C4':(67.7,5.5,1),
'U1':(71,5.5,2),'C5':(71,9.2,2),'L1':(76.8,9.6,0),'C6':(83.2,7,0),'C7':(83.2,10.2,0),'R1':(75.4,2.2,0),'R2':(75.4,4.2,0),'R3':(56,15.2,0),'R4':(60,15.2,0),'C8':(64,15.2,0),
'U2':(79.25,29,1),'R18':(71.2,17.2,0),'C11':(74.6,17.2,0),'R5':(78,17.2,0),'C9':(82.2,16.6,0),'C10':(86.6,17.2,0),'R6':(66,36.5,1),'JP6':(71.2,14.5,0),'JP7':(74.9,14.5,0),'JP5':(85.6,40.6,0),
'U3':(42,28,0),'C12':(35.5,24,1),'C13':(35.5,27.2,1),'C15':(35.5,30.4,1),'C14':(38,20.6,0),'C16':(44.4,20.6,0),'R7':(48.6,27.8,0),'R8':(48.6,30.2,0),
'R9':(21,20.5,0),'R10':(21,22.8,0),'R11':(25.8,20.5,0),'R12':(25.8,22.8,0),'R13':(21,27,0),'R14':(21,29.4,0),'R15':(25.8,27,0),'R16':(25.8,29.4,0),'R17':(25.8,31.8,0),
'J3':(27.05,54.5,0),'D4':(27,45.4,0),'R25':(34.6,46.2,0),'R26':(34.6,48.5,0),'U4':(43,43,0),'C17':(48.8,38.8,0),'Q1':(52,42.6,0),'Q2':(57,42.6,0),'R27':(52,46.6,0),'R28':(57,46.6,0),
'SW1':(39,54.2,0),'SW2':(48.2,54.2,0)}
for i in range(6): pos[f'LED{i+1}']=(56+i*4.6,55.4,0); pos[f'R{19+i}']=(56+i*4.6,52.6,0)
assert set(pos)==set(P)
def rot(x,y,r):
    for _ in range(r): x,y=-y,x
    return x,y
pads=[] # ref,pin,net,x,y,w,h,drill,slot,layers
for r,(cx,cy,q) in pos.items():
    fp,_=F[P[r]['pkg']]
    for pin in P[r]['pins']: assert pin in fp,(r,pin)
    for pin,l in fp.items():
        net=P[r]['pins'].get(pin,('',None))[1] or f'NC_{r}_{pin}'
        for s in l:
            x,y=rot(s[0],s[1],q);w_,h_=(s[3],s[2]) if q%2 else (s[2],s[3])
            pads.append(dict(ref=r,pin=pin,net=net,x=round(cx+x,4),y=round(cy+y,4),w=w_,h=h_,drill=s[4] if len(s)>4 else 0,slot=s[5] if len(s)>5 else 0,round=len(s)==5 and not(pin=='1')))
def body(r):
    b=F[P[r]['pkg']][1];cx,cy,q=pos[r]
    if r=='J2': return (0,29-15.45,11.9,29+15.45)
    if r=='U2': return (cx-9.76,cy-9,cx+15.75,cy+9)
    if r=='U1' or b: 
        a,c=(b[1],b[0]) if q%2 else b
        return (cx-a/2,cy-c/2,cx+a/2,cy+c/2)
def court(r):
    b=body(r);q=[p for p in pads if p['ref']==r]
    return (min([b[0]]+[p['x']-p['w']/2 for p in q])-.15,min([b[1]]+[p['y']-p['h']/2 for p in q])-.15,max([b[2]]+[p['x']+p['w']/2 for p in q])+.15,max([b[3]]+[p['y']+p['h']/2 for p in q])+.15)
# short escape + via for each surface ground pad, placed before routing
import math
FAN=[]
def gap(r,q): return math.hypot(max(0,r[0]-q[2],q[0]-r[2]),max(0,r[1]-q[3],q[1]-r[3]))
def rc(x,y,w,h): return (x-w/2,y-h/2,x+w/2,y+h/2)
for p_ in [q for q in pads if q['net']=='GND' and not q['drill'] and not(q['ref']=='U2' and q['pin']=='39')]:
    best=None
    for ux,uy in((1,0),(-1,0),(0,1),(0,-1)):
        half=(p_['w'] if ux else p_['h'])/2
        for extra in(.45,.6,.8,1.0,1.3,1.6,2.0):
            vx,vy=p_['x']+ux*(half+extra),p_['y']+uy*(half+extra)
            if not(1<vx<W-1 and 1<vy<H-1) or(vx>88.6 and 14<vy<44): continue
            via=rc(vx,vy,.6,.6);tr=(min(p_['x'],vx)-.15,min(p_['y'],vy)-.15,max(p_['x'],vx)+.15,max(p_['y'],vy)+.15)
            m=9
            for q in pads:
                if q is p_: continue
                b=rc(q['x'],q['y'],q['w'],q['h'])
                if q['net']=='GND': m=min(m,9 if gap(via,b)>.15 else 0)
                else: m=min(m,gap(via,b),gap(tr,b))
            for hx,hy,hd in NPTH: m=min(m,math.hypot(vx-hx,vy-hy)-hd/2-.3-.1)
            for f in FAN:
                d=math.hypot(f[2]-vx,f[3]-vy);m=min(m,9 if d>.6 else 0)
            if m<.22: continue
            sc=min(m,.7)*2-extra*.5
            if best is None or sc>best[0]: best=(sc,p_['x'],p_['y'],round(vx,3),round(vy,3),p_['ref']+'.'+p_['pin'])
    if best: FAN.append((best[1],best[2],best[3],best[4],best[5]))
    else: print('no escape',p_['ref'],p_['pin'])
WIDTH={'VIN_RAW':.8,'VIN_F':.8,'VBUCK':.8,'SW':.8,'3V3':.5,'VBUS':.5}
KEEP=(89.2,14.5,95.1,43.5)
if __name__=='__main__':
    C={r:court(r) for r in pos}
    for i,(a,b) in enumerate(HOLES): C[f'H{i}']=(a-3.1,b-3.1,a+3.1,b+3.1)
    k=list(C);bad=0
    for i in range(len(k)):
        for j in range(i):
            a,b=C[k[i]],C[k[j]]
            if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]: print('overlap',k[i],k[j],[round(v,2) for v in a],[round(v,2) for v in b]);bad=1
    ids={n:i for i,n in enumerate(sorted({p['net'] for p in pads}))}
    with open('in.txt','w') as f:
        f.write(f"{W} {H} {ids['GND']} {len(ids)}\n")
        inv=sorted(ids,key=ids.get)
        for n in inv: f.write(f"{WIDTH.get(n,.25)} {0 if n.startswith('NC_') or n=='GND' else 1}\n")
        f.write(f"{len(pads)+2*len(FAN)}\n")
        for x1,y1,x2,y2,_ in FAN:
            f.write(f"{ids['GND']} {x2} {y2} .6 .6 1\n{ids['GND']} {(x1+x2)/2} {(y1+y2)/2} {abs(x1-x2)+.3} {abs(y1-y2)+.3} 0\n")
        for p in pads: f.write(f"{ids[p['net']]} {p['x']} {p['y']} {p['w']} {p['h']} {1 if p['drill'] else 0}\n")
        f.write(f"{len(NPTH)}\n"+''.join(f"{x} {y} {d}\n" for x,y,d in NPTH))
        f.write(' '.join(map(str,KEEP))+'\n')
    open('nets.txt','w').write('\n'.join(inv)); print(len(pads),'pads',len(ids),'nets','BAD' if bad else 'placement ok')
