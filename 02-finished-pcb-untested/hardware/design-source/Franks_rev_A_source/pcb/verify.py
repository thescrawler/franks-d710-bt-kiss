# Reads only the Gerber and drill files, rebuilds the copper, extracts which pads are joined, compares with the schematic.
import re,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ND
import sys
K=40 # px/mm
W,H=95,58
def load(fn):
    im=Image.new('1',(W*K+1,H*K+1));d=ImageDraw.Draw(im);ap={};cur=None;x=y=0;reg=None;dark=1
    for s in re.findall(r'%[^%]*%|[^*%]+\*',open(fn).read()):
        s=s.strip().strip('%').rstrip('*')
        if m:=re.match(r'ADD(\d+)([CRO]),([\d.]+)(?:X([\d.]+))?',s):ap[int(m[1])]=(m[2],float(m[3]),float(m[4] or 0));continue
        if s in('LPD','LPC'):dark=int(s=='LPD');continue
        if s=='G36':reg=[];continue
        if s=='G37':
            if len(reg)>2:d.polygon(reg,fill=dark)
            reg=None;continue
        if m:=re.fullmatch(r'D(\d\d+)',s):cur=ap[int(m[1])];continue
        if m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])',s):
            nx,ny=int(m[1])/1e6*K,(H-int(m[2])/1e6)*K
            if reg is not None:reg.append((nx,ny))
            elif m[3]=='1':
                r=cur[1]*K/2;d.line((x,y,nx,ny),fill=dark,width=max(1,int(round(2*r))))
                for a,b in((x,y),(nx,ny)):d.ellipse((a-r,b-r,a+r,b+r),fill=dark)
            elif m[3]=='3':
                if cur[0]=='C':r=cur[1]*K/2;d.ellipse((nx-r,ny-r,nx+r,ny+r),fill=dark)
                else:d.rectangle((nx-cur[1]*K/2,ny-cur[2]*K/2,nx+cur[1]*K/2,ny+cur[2]*K/2),fill=dark)
            x,y=nx,ny
    return np.array(im)
def drills(fn):
    o=[];t={};c=None
    for s in open(fn):
        s=s.strip()
        if m:=re.fullmatch(r'(T\d+)C([\d.]+)',s):t[m[1]]=float(m[2])
        elif s in t:c=t[s]
        elif m:=re.match(r'X([\d.]+)Y([\d.]+)(?:G85X([\d.]+)Y([\d.]+))?',s):
            x,y=float(m[1]),float(m[2])
            if m[3]:x,y=(x+float(m[3]))/2,(y+float(m[4]))/2
            o.append((x,H-y,c))
    return o
if __name__=='__main__':
    cu=[load('gerber/Franks-F_Cu.gtl'),load('gerber/Franks-B_Cu.gbl')]
    lab=[ND.label(c,np.ones((3,3)))[0] for c in cu];par={}
    def f(a):
        par.setdefault(a,a)
        while par[a]!=a:a=par[a]
        return a
    ph=drills('gerber/Franks-PTH.drl')
    for x,y,d in ph:
        a=[(l,lab[l][int(round(y*K)),int(round(x*K))]) for l in(0,1)];assert a[0][1] and a[1][1],(x,y)
        par[f(a[0])]=f(a[1])
    import place
    net={};grp={}
    for p in place.pads:
        g=f((0,lab[0][int(round(p['y']*K)),int(round(p['x']*K))]));assert g[1]
        net.setdefault(p['net'],set()).add(g);grp.setdefault(g,set()).add(p['net'])
    print('opens:',[n for n,g in net.items() if len(g)>1],' shorts:',[v for v in grp.values() if len(v)>1],f' | {len(place.pads)} pads, {len(net)} nets, {len(ph)} plated holes, read from the Gerbers')
    assert all(len(g)==1 for g in net.values()) and all(len(v)==1 for v in grp.values())
    col=np.zeros((H*K+1,W*K+1,3),np.uint8)
    for side,(cl,ml,sl) in enumerate((('F_Cu.gtl','F_Mask.gts','F_Silkscreen.gto'),('B_Cu.gbl','B_Mask.gbs','B_Silkscreen.gbo'))):
        m=load('gerber/Franks-'+ml);s=load('gerber/Franks-'+sl);c=cu[side]
        col[:]=(20,74,48);col[c]=(34,120,74);col[m]=(150,140,90);col[m&c]=(214,178,92);col[s&~m]=(245,245,240)
        im=Image.fromarray(col.copy());d=ImageDraw.Draw(im)
        for x,y,q in ph+drills('gerber/Franks-NPTH.drl'):r=q*K/2;d.ellipse((x*K-r,y*K-r,x*K+r,y*K+r),fill=(15,15,18))
        if side:im=im.transpose(Image.FLIP_LEFT_RIGHT)
        im.save(f'side{side}.png');im.resize((1520,928),Image.LANCZOS).save(f'side{side}_s.png')
    Image.fromarray(np.dstack([cu[0]*200,np.zeros_like(cu[0],np.uint8),cu[1]*160]).astype(np.uint8)).resize((1520,928),Image.LANCZOS).save('cu.png')
