import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon
from matplotlib.backends.backend_pdf import PdfPages
from design import P
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42})
INK='#1b2a33';NET='#0b5c8a';RED='#b3261e';GRY='#6b7780'
def netcol(n): return {'GND':'#444','3V3':'#a33b00','VBUCK':'#a33b00','VIN_RAW':'#a33b00','VIN_F':'#a33b00','VBUS':'#a33b00'}.get(n,NET)
def page(title,sub):
    f=plt.figure(figsize=(11,8.5)); a=f.add_axes([0,0,1,1]); a.set_xlim(0,220); a.set_ylim(170,0); a.axis('off')
    a.add_patch(Rectangle((5,5),210,160,fill=False,ec=INK,lw=1)); a.text(9,12,title,fontsize=14,weight='bold',color=INK); a.text(9,17,sub,fontsize=8,color=GRY)
    a.text(211,163,'Franks rev A  |  2026-12-16  |  Same net name = connected, on any sheet',fontsize=7,ha='right',color=GRY); return f,a
def ic(a,ref,x,y,w=34,left=None,step=5):
    p=P[ref]; pins=list(p['pins'].items())
    used=[q for q in pins if q[1][1]]; nc=[q[0] for q in pins if not q[1][1]]
    if left is None: left=[k for k,_ in used[:(len(used)+1)//2]]
    Lp=[(k,p['pins'][k]) for k in left]; Rp=[q for q in used if q[0] not in left]
    h=step*(max(len(Lp),len(Rp))+.6)
    a.add_patch(Rectangle((x,y),w,h,fc='#f4f7f8',ec=INK,lw=1.2)); a.text(x,y-1.5,f"{ref}  {p['val']}",fontsize=8,weight='bold',color=INK)
    for side,l in((-1,Lp),(1,Rp)):
        for i,(k,(nm,net)) in enumerate(l):
            yy=y+step*(i+.8); x0=x if side<0 else x+w
            a.plot([x0,x0+side*6],[yy,yy],color=INK,lw=.9)
            a.text(x0-side*1,yy,nm,fontsize=6.3,va='center',ha='left' if side<0 else 'right',color=INK)
            a.text(x0+side*3,yy-.5,k,fontsize=5,va='bottom',ha='center',color=GRY)
            a.text(x0+side*6.8,yy,net,fontsize=6.6,va='center',ha='right' if side<0 else 'left',color=netcol(net),weight='bold')
    if nc: a.text(x,y+h+3,'Not connected: '+', '.join(nc),fontsize=5.5,color=GRY)
    return h
def two(a,ref,x,y):
    p=P[ref]; (k1,(n1,a1)),(k2,(n2,b1))=list(p['pins'].items()); c=INK if p['fit'] else RED; t=ref.rstrip('0123456789'); m=y+9
    a.text(x,y-.8,a1,fontsize=6.2,ha='center',color=netcol(a1),weight='bold')
    a.plot([x,x],[y,m-3],color=c,lw=.9); a.plot([x,x],[m+3,y+18],color=c,lw=.9)
    if b1=='GND':
        for i,wd in enumerate((2,1.3,.6)): a.plot([x-wd,x+wd],[y+18+i*.7]*2,color=c,lw=.9)
    else: a.text(x,y+20.5,b1,fontsize=6.2,ha='center',color=netcol(b1),weight='bold')
    if t=='R' or t=='F': a.add_patch(Rectangle((x-1.3,m-3),2.6,6,fill=False,ec=c,lw=1,ls='-' if p['fit'] else '--'))
    elif t=='C':
        a.plot([x,x],[m-3,m-.7],color=c,lw=.9);a.plot([x,x],[m+3,m+.7],color=c,lw=.9)
        a.plot([x-2,x+2],[m-.7]*2,color=c,lw=1.4);a.plot([x-2,x+2],[m+.7]*2,color=c,lw=1.4)
    elif t in('D','LED'):
        a.plot([x,x],[m-3,m+3],color=c,lw=.9); a.add_patch(Polygon([(x-2,m-1.7),(x+2,m-1.7),(x,m+1.5)],fc='white',ec=c,lw=1));a.plot([x-2,x+2],[m+1.5]*2,color=c,lw=1.3)
        if ref=='D1': a.add_patch(Polygon([(x-2,m+1.5),(x+2,m+1.5),(x,m-1.7)],fill=False,ec=c,lw=1))
    elif t=='L':
        import numpy as np; th=np.linspace(0,1,80); a.plot(x+1.5*np.abs(np.sin(th*np.pi*4)),m-3+6*th,color=c,lw=1.1)
    else:
        a.add_patch(Circle((x,m-2),.6,fc='white',ec=c));a.add_patch(Circle((x,m+2),.6,fc='white',ec=c));a.plot([x,x],[m-3,m-2.6],color=c);a.plot([x,x],[m+3,m+2.6],color=c);a.plot([x+1.8,x+1.8],[m-2.3,m+2.3],color=c,lw=1.1)
    a.text(x+2.8,m-.8,ref,fontsize=6.6,weight='bold',color=c); a.text(x+2.8,m+1.8,(p['val'] if len(p['val'])<15 else p['val'].replace(' = ','=\n',1)),fontsize=5.8,color=c,va='center')
    if not p['fit']: a.text(x+2.8,m+4.4,'not fitted',fontsize=5.2,color=c)
def row(a,refs,x,y,dx=19):
    for i,r in enumerate(refs): two(a,r,x+i*dx,y)
def note(a,x,y,t,c=INK,fs=7): a.text(x,y,t,fontsize=fs,color=c,va='top',linespacing=1.45)
def sec(a,x,y,t): a.text(x,y,t,fontsize=9,weight='bold',color=INK)
pp=PdfPages('schem.pdf')
f,a=page('Schematic 1 of 4: 12 V power','Truck 12 V in, protected, down to 3.3 V. USB feeds the same buck through its own diode, so neither can push back into the other.')
sec(a,12,27,'Input protection'); ic(a,'J1',24,36,24,left=[]); row(a,['F1','D1','D2','D3'],86,34,24)
sec(a,12,66,'Buck converter'); ic(a,'U1',38,74,34,left=['5','4','2']); row(a,['C1','C2','C3','C4'],116,72,24)
row(a,['C5','L1','R1','R2','C6','C7'],24,108,24)
sec(a,170,104,'Input volts sense'); row(a,['R3','R4','C8'],172,108,16)
note(a,12,138,'Output = 0.8 V x (1 + 69.8k / 22.1k) = 3.33 V. L1, output capacitors, divider and 100 nF boot capacitor are TI\'s datasheet values for 3.3 V at 400 kHz.\nU1 runs from 4 V to 65 V (70 V absolute max). D1 clamps surges at about 53 V, below that limit. D2 blocks a reversed battery.\nFit an inline 1 A fuse at the battery or fuse-block end too: it protects the wire, F1 only protects the board.')
pp.savefig(f)
f,a=page('Schematic 2 of 4: ESP32','Original ESP32 (Bluetooth Classic). Radio UART stays on GPIO16 and GPIO17, as on Franks today.')
ic(a,'U2',34,28,46,left=['2','3','25','6','12','9','8','37','1','15','38','39'],step=4.9)
row(a,['C9','C10','R5','C11','SW1'],122,28,18); row(a,['R6','SW2','R18','JP5','JP6','JP7'],118,56,16.5)
sec(a,12,98,'Status lights'); row(a,['R19','R20','R21','R22','R23','R24'],24,104,32); row(a,['LED1','LED2','LED3','LED4','LED5','LED6'],24,130,32)
pp.savefig(f)
f,a=page('Schematic 3 of 4: radio side','Male DB9 wired like a PC port. Plugs straight into the PG-5G cable, no null-modem adapter.')
ic(a,'U3',38,30,40,left=['1','3','4','5','11','10','12','9']); ic(a,'J2',158,32,32,left=['2','3','5','7','8','SH'],step=6)
row(a,['R7','R8','C12','C13','C14','C15','C16'],20,82,19)
sec(a,12,111,'Wiring selectors, marked S and X on the board'); row(a,['R9','R10','R11','R12'],22,117,20)
sec(a,108,111,'RTS / CTS'); row(a,['R13','R14','R15','R16','R17'],114,117,20)
note(a,12,145,'Data: R9 + R10 fitted = S (default). To swap, move both to R11 + R12 = X. Never fit both pairs.\nR13 is today\'s 7-8 bridge. With it in, the radio sees its own RTS come back as CTS. R14 only listens.\nRemove R13 BEFORE fitting R15 or R17, or the chip\'s output fights the radio\'s RTS.',fs=6.8)
pp.savefig(f)
f,a=page('Schematic 4 of 4: USB-C for flashing','Debug and firmware loading only. Not in the radio data path.')
ic(a,'J3',44,32,30,left=['A4B9','A1B12','SH']); ic(a,'D4',150,32,28,left=['1','2','3'])
ic(a,'U4',44,78,36,left=['16','4','5','6','1']); ic(a,'Q1',140,78,20,left=['1']); ic(a,'Q2',140,104,20,left=['1'])
row(a,['R25','R26','C17','R27','R28'],30,122,30)
pp.savefig(f)
from PIL import Image
for img,t,sub,n in (('pcb/side0.png','Finished board, top: 3.7 x 2.3 inches','Drawn from the actual Gerber files, not a mock-up.','White names are parts. R11, R12, R15, R16, R17 and JP5 to JP7 stay empty. The dark block at the right edge is kept clear for the antenna.'),
                    ('pcb/side1.png','Finished board, bottom','Drawn from the actual Gerber files. Almost solid ground, with the setup notes printed on it.','Checks run: 0.2 mm minimum spacing, every net connected, no shorts. The circuit was read back out of the Gerbers and matches the schematic on all 244 pads.')):
    f,a=page(t,sub); im=Image.open(img).resize((1900,1160),Image.LANCZOS); a.imshow(im,extent=[13,207,143,24.6],aspect='auto',zorder=2); a.set_xlim(0,220); a.set_ylim(170,0); note(a,13,148,n); pp.savefig(f,dpi=200)
pp.close()
