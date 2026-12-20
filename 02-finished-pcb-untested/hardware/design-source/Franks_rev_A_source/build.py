import csv,re,collections,os,shutil,zipfile
from design import P
from reportlab.lib.pagesizes import letter
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import subprocess,glob
D=[x for x in subprocess.check_output(['fc-list',':family=DejaVu Sans','file'],text=True).replace(':','').split()]
reg=[x for x in D if x.endswith('DejaVuSans.ttf')][0]; bold=[x for x in D if x.endswith('DejaVuSans-Bold.ttf')][0]
pdfmetrics.registerFont(TTFont('S',reg));pdfmetrics.registerFont(TTFont('B',bold));pdfmetrics.registerFontFamily('S',normal='S',bold='B',italic='S',boldItalic='B')
fit=[p for p in P.values() if p['fit']]
g=collections.OrderedDict()
for p in fit: g.setdefault(p['mpn'],[]).append(p)
THT={'J1','J2','C1x'}
J={'J3':18,'U2':39,'J1':2,'J2':11}
joints=sum(J.get(p['ref'],len(p['pins'])) for p in fit if p['ref'] not in('J1','J2')); tht=13
parts=sum(p['price'] for p in fit); ext=len({p['mpn'] for p in fit if p['ext']}); uniq=len(g)
live=sum(p['price'] for p in fit if p['src']=='live')
def jlc(n,std=False):
    d=collections.OrderedDict()
    d['Bare boards']=4 if n==5 else 7
    d['Assembly setup']=25.56 if std else 8.18
    d['Stencil']=8.21 if std else 1.53
    d['Part loading fees']=uniq*1.53 if std else ext*3.07
    if std: d['Handling']=14.93
    d['Solder joints']=n*joints*.0016
    d['Hand-soldered connectors']=3.50+n*tht*.0173
    d['Parts, with 15% spares']=n*parts*1.15
    return d
def tot(d): return sum(d.values())
pw={}
for n in(5,10): pw[n]=(5+29+n*parts*1.5, 5+150+n*parts*2.5)
two=jlc(5);two['Solder joints']*=.4;two['Hand-soldered connectors']=3.5+2*tht*.0173;two['Parts, with 15% spares']*=.4;print('assemble 2 of 5: eco %.0f'%tot(two), 'std %.0f'%(tot(jlc(5,True))-.6*(5*joints*.0016+5*parts*1.15)-3*tht*.0173))
print(f'joints {joints} parts/board {parts:.2f} (live {live:.2f}) ext {ext} uniq {uniq}')
for n in(5,10): print(n,{k:round(v,2) for k,v in jlc(n).items()},'eco %.2f std %.2f'%(tot(jlc(n)),tot(jlc(n,True))),'pcbway %.0f-%.0f'%pw[n])
out='Franks_rev_A';shutil.rmtree(out,ignore_errors=True);os.makedirs(out+'/franks_fw')
for f in glob.glob('franks_fw/*'): shutil.copy(f,out+'/franks_fw')
FP={'R0603':'Resistor_SMD:R_0603_1608Metric','C0603':'Capacitor_SMD:C_0603_1608Metric','C0805':'Capacitor_SMD:C_0805_2012Metric','C1206':'Capacitor_SMD:C_1206_3216Metric','C1210':'Capacitor_SMD:C_1210_3225Metric','LED0603':'LED_SMD:LED_0603_1608Metric','F1206':'Fuse:Fuse_1206_3216Metric','SMB':'Diode_SMD:D_SMB','SMA':'Diode_SMD:D_SMA','SOT-23':'Package_TO_SOT_SMD:SOT-23','SOT-23-6':'Package_TO_SOT_SMD:SOT-23-6','SOIC-16':'Package_SO:SOIC-16_3.9x9.9mm_P1.27mm','WROOM-32E':'RF_Module:ESP32-WROOM-32E','USBC-16P':'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12','SJ2':'Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm'}
XP={'A4B9':['A4','A9','B4','B9'],'A1B12':['A1','A12','B1','B12'],'A6B6':['A6','B6'],'A7B7':['A7','B7']}
def key(r): m=re.match(r'(\D+)(\d+)',r);return m[1],int(m[2])
with open(out+'/Franks_BOM_v2.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['Comment','Designator','Footprint','JLCPCB Part #','Manufacturer Part / spec','Qty','Est unit USD at 10','Extended','Part number checked 2026-12-16'])
    for m,l in g.items(): p=l[0];w.writerow([p['val'],','.join(sorted((q['ref'] for q in l),key=key)),p['pkg'],p['lcsc'],m,len(l),p['price'],'yes' if p['ext'] else 'no','yes' if p['src']=='live' else 'CONFIRM'])
nets=collections.OrderedDict()
for p in P.values():
    for k,(nm,n) in p['pins'].items():
        if n:
            for kk in XP.get(k,[k]): nets.setdefault(n,[]).append((p['ref'],kk))
with open(out+'/Franks_netlist.net','w') as f:
    f.write('(export (version "E")\n (components\n')
    for p in P.values(): f.write(f'  (comp (ref "{p["ref"]}") (value "{p["val"]}{"" if p["fit"] else " DNP"}") (footprint "{FP.get(p["pkg"],"")}"))\n')
    f.write(' )\n (nets\n')
    for i,(n,l) in enumerate(nets.items(),1): f.write(f'  (net (code "{i}") (name "{n}")'+''.join(f' (node (ref "{r}") (pin "{k}"))' for r,k in l)+')\n')
    f.write(' )\n)\n')
t=open(out+'/Franks_netlist.net').read(); assert t.count('(')==t.count(')') 
INK=colors.HexColor('#1b2a33');BL=colors.HexColor('#0b5c8a')
b=ParagraphStyle('b',fontName='S',fontSize=9.6,leading=13.6,textColor=INK,spaceAfter=6)
h1=ParagraphStyle('h1',parent=b,fontName='B',fontSize=19,leading=23,spaceAfter=4);h2=ParagraphStyle('h2',parent=b,fontName='B',fontSize=12.5,leading=16,spaceBefore=9,spaceAfter=4,textColor=BL,keepWithNext=1)
li=ParagraphStyle('li',parent=b,leftIndent=13,bulletIndent=2,spaceAfter=3.5);sm=ParagraphStyle('sm',parent=b,fontSize=7.4,leading=9.6,spaceAfter=0);smb=ParagraphStyle('smb',parent=sm,fontName='B',textColor=colors.white)
def T(rows,w,hdr=True):
    t=Table([[Paragraph(str(c),smb if hdr and i==0 else sm) for c in r] for i,r in enumerate(rows)],colWidths=w,repeatRows=1 if hdr else 0)
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),BL),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#c8d2d7')),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]));return t
def B(*x): return [Paragraph(i,li,bulletText='•') for i in x]
def foot(c,d): c.setFont('S',7);c.setFillColor(colors.HexColor('#6b7780'));c.drawString(50,28,'Franks rev A design package  |  2026-12-16');pass
def mk(fn,s): SimpleDocTemplate(fn,pagesize=letter,leftMargin=50,rightMargin=50,topMargin=46,bottomMargin=46,title='Franks rev A design package').build(s,onFirstPage=foot,onLaterPages=foot)
e5,e10=tot(jlc(5)),tot(jlc(10)); s5,s10=tot(jlc(5,1)),tot(jlc(10,1))
m=lambda x:f'${x:,.0f}'
s=[Paragraph('Franks rev A',h1),Paragraph('One-board Bluetooth bridge for the Kenwood TM-D710GA. Prepared for JP, W7MIS.',b),
Paragraph('What this board is',h2),Paragraph('An ESP32, an RS-232 chip, a truck-proof 12 V supply and a male DB9 on one board, 3.7 x 2.3 inches (95 x 58 mm). It plugs straight into the PG-5G cable. The jumpers, the DB9 module and the null-modem adapter all go away.',b),
Paragraph('How each problem gets fixed',h2),T([['Today','Rev A'],
['Bluetooth drops and will not come back','Firmware restarts its own Bluetooth about a second after a drop is detected, so the phone always finds a fresh listener. Pairing is stored in flash and kept, so no unpairing.'],
['KISS is lost when the radio restarts','Franks watches for the radio\'s "cmd:" prompt, which only shows outside KISS, then sends KISS ON and RESTART. It also checks a silent radio every 2 minutes and whenever the phone connects.'],
['It comes apart','One soldered board, jack screws on the DB9, screw terminal for power, four mounting holes.'],
['Garbled packets','Data with no phone connected is thrown away, never replayed. A phone that joins mid-packet starts at the next whole one. Every byte passes unchanged.'],
['Flaky USB power','Direct 12 V with fuse, surge clamp and reversed-battery protection. It keeps running down to roughly 4.5 V during cranking.']],[150,362]),
Paragraph('Findings that shaped the design',h2)]+B(
'<b>The null-modem adapter makes sense now.</b> Common DB9 modules have a female socket wired like a modem. PG-5G is also wired to expect a PC, so two of the same kind met and the adapter swapped them. Rev A is male and wired like a PC: pin 2 in from the radio, pin 3 out to the radio. Your connectors (female module, female cable, double-male null modem) fit that exactly, so S is the default. Moving two resistors to X still swaps it.',
'<b>The 7-8 bridge probably does something.</b> Through the cable it hands the radio\'s "ready to send?" line back as "yes, go ahead". Rev A keeps it, fitted by default.',
'<b>GPIO27 is a transmit enable.</b> The Franks Dual 0.2 source JP sent settles it: GPIO27 to ground lets the phone send to the radio, open blocks it. That is why the Kenwood got nothing without the wire. An earlier version of this document guessed flow control, which was wrong. R18 keeps it enabled for that firmware. The new firmware does not need it.',
'<b>Likely cause of the Bluetooth lockup.</b> In that source, if a second connection arrives while the first still looks open, the bridge stops passing data until it is power-cycled. A phone calling back after a dropped link could trigger exactly that. The new firmware treats the same phone calling back as proof the old link is dead, and starts fresh. That older source also never sends KISS ON, by design, which matches the other failure. That build names itself "Franks-710" or "Franks-710-Classic", not "Franks 2.0", so the one in the truck may be a different version.',
'<b>Rev A can run both firmwares.</b> Pins match Franks Dual, including RTS/CTS on 25 and 26. JP6 and JP7 are only for that older firmware. The new firmware handles Android and iPhone by itself.',
'<b>The TNC mode is not the missing step.</b> Your 710 wakes up in the mode it was shut off in, Packet12. That is the mode Franks needs, so KISS ON and RESTART should be enough after a power cycle.',
'<b>The 710 has a known KISS bug.</b> If a packet from the phone contains the characters TC 0 and a carriage return, the control head drops out of TNC mode. Franks logs it when it happens. A workaround used by the Winlink team is built in but off: <font face="B">escc on</font>.')
s+=[Paragraph('One choice that differs from the brief',h2),Paragraph('The brief says to do nothing if the radio answers ON. But a radio that answers in text is, by definition, not running KISS yet: the setting is on and the RESTART is missing. So Franks sends RESTART in that case. <font face="B">onreset off</font> goes back to the brief\'s version.',b),
Paragraph('Where the order stands',h2)]+B('<b>The parts list and preview are checked.</b> JLCPCB matched all 31 lines and had them in stock on December 16. The placement preview was checked part by part, and every chip, diode, light and connector sits the right way around.','<b>Use the v2 files:</b> Franks_BOM_v2.csv and Franks_CPL_v2.csv. The first placement file had several parts turned wrong. The Gerbers did not change.','<b>Two approvals come after you pay:</b> the production file and the parts placement. Check both pictures against the preview before saying yes.','<b>Test the firmware on a spare ESP32 first.</b> The logic passed 23 simulated-radio checks but has not been built with the real ESP32 tools.')+[PageBreak(),Paragraph('Firmware',h1),Paragraph('Arduino sketch, in the zip. Board "ESP32 Dev Module", partition "Huge APP", Arduino-ESP32 core 2.0.15. Wi-Fi is never started. Default name "Franks 2.0", 9600 baud.',b),
Paragraph('KISS restore',h2),T([['Step','What happens'],['Trigger','Franks powers up, radio RTS comes on, phone connects, a "cmd:" prompt appears outside a packet, the radio is silent for 2 minutes, or you tap BOOT.'],['Wait','If the app is typing its own setup, Franks stays quiet until 5 seconds after it stops. It never cuts into a packet.'],['Ask','Sends KISS. No answer means already in KISS, or radio off: leave it alone.'],['Fix','OFF: send KISS ON, wait for the prompt, send RESTART. Never less than 100 ms between sends.'],['Give up','After 3 failed tries the red light comes on and it stops.']],[70,442]),
Spacer(1,4),Paragraph('If someone has been typing commands, Franks will not probe until it sees a "cmd:" prompt. Otherwise, in converse mode, its own text could go out over the air.',b),
Paragraph('Lights and button',h2),T([['Light','Meaning'],['PWR','3.3 V is good'],['LINK','Phone connected. Fast blink: open for pairing'],['BT / RX / TX','Bluetooth data, data from radio, data to radio'],['FLT','Radio refused KISS. Blinking: Bluetooth link is stuck and about to restart'],['BOOT button','Tap: check KISS now. Hold 3 seconds: open pairing for 2 minutes. Do not hold it while powering up.']],[95,417]),
Spacer(1,4),Paragraph('Pairing is open for 5 minutes on a new board, for 2 minutes after the power is cut and restored, or after a 3 second hold on BOOT. The rest of the time it is closed, so a stranger in a parking lot cannot key your radio.',b),
Paragraph('USB settings, 115200 baud',h2),Paragraph('<font face="B">show</font>, <font face="B">check</font>, <font face="B">pair</font>, <font face="B">name</font>, <font face="B">baud</font>, <font face="B">kiss on/off</font>, <font face="B">gap</font> ms, <font face="B">idle</font> seconds, <font face="B">onreset on/off</font>, <font face="B">fresh on/off</font>, <font face="B">ios on/off</font>, <font face="B">ioslock on/off</font>, <font face="B">escc on/off</font>. <font face="B">show</font> also lists input volts and counts of brownouts, crashes and watchdog resets.',b),
Paragraph('Always-on power',h2),Paragraph('Franks draws an estimated 1 amp-hour a day or less. If the truck battery sits under 11.8 V for 10 minutes with no phone connected, it goes to sleep and checks once a minute until the voltage is back above 12.3 V. <font face="B">lowv 0</font> turns that off. On a plain ESP32 it is off by itself. It guards against Franks draining the battery, not the radio, which draws far more when left on.',b),
Paragraph('Which phones and apps',h2),Paragraph('Android and iPhone both work with no switch and no setting. Franks listens for both and serves whichever connects first, one at a time.',b),
T([['Phone','First time','Apps'],['Android','Pair Franks in Bluetooth settings, then pick it in the app','Radio Atlas, APRSdroid, others that use a KISS TNC over Bluetooth'],['iPhone','Skip Bluetooth settings. Pick Franks inside the app and tap Pair once','aprs.fi, RadioMail, APRSSwift, others that use BLE KISS TNCs']],[60,232,220]),
Spacer(1,4),Paragraph('Leave any "KISS init" option off in the app, since Franks handles it. Radio Atlas redials by itself within about 8 seconds of noticing a drop, then about every 30 seconds. If an iPhone app will not pair, <font face="B">ioslock off</font> drops the pairing step, but then anyone in range can connect.',b),
PageBreak()]
mk('front.pdf',s)
rows=[['Ref','Part','LCSC','Qty','Each','Type']]
for mm,l in g.items():
    p=l[0];c=p['lcsc'] or 'match spec'
    if p['src']!='live': c+=' *'
    rows.append([', '.join(sorted((q['ref'] for q in l),key=key)),(mm if mm==p['val'] or p['ref'][0] in'RCLF' or mm.startswith('0603') else f"{mm}"),c,len(l),f"${p['price']:.3f}".rstrip('0') if p['price']<.1 else f"${p['price']:.2f}",'Extended' if p['ext'] else 'Basic'])
a,c=jlc(5),jlc(10);a2,c2=jlc(5,1),jlc(10,1)
cr=[['JLCPCB line','5 boards, Economic','10 boards, Economic','5 boards, Standard','10 boards, Standard']]
for k in a2: cr.append([k]+[f'${d[k]:.2f}' if k in d else '-' for d in(a,c,a2,c2)])
cr.append(['<b>Total before shipping</b>']+[f'<b>${tot(d):.2f}</b>' for d in(a,c,a2,c2)]);cr.append(['Per board']+[f'${tot(d)/n:.2f}' for d,n in((a,5),(c,10),(a2,5),(c2,10))])
s=[Paragraph('Parts list',h1),Paragraph(f'{len(fit)} parts per board, about ${parts:.2f}. Every line has a JLCPCB part number. All of them were matched on JLCPCB\'s order page on December 16. Stock moves daily. Some small-part prices are estimates.',b),T(rows,[130,158,88,32,42,62]),
Paragraph('Not fitted: R11, R12, R15, R16, R17. JP5, JP6 and JP7 are bare copper. The CH340C USB chip is only rated down to -20 C. It is not in the radio path.',b),PageBreak(),
Paragraph('Cost estimate',h1),Paragraph('Checked December 16, 2026. JLCPCB\'s setup, stencil, joint and loading fees are published prices. Bare-board prices, hand-soldering and some small-part prices are estimates.',b),T(cr,[132,95,95,95,95]),
Paragraph('<b>Actual quote, December 16:</b> $132.44 for 5 boards, all assembled on the Standard line, plus $29.57 estimated shipping, less a $10 coupon: $152.01 in the cart. The table above is the estimate made before that.',b),
Paragraph('PCBWay',h2),T([['','5 boards','10 boards'],['Rough range before shipping']+[f'{m(x[0])} to {m(x[1])}' for x in(pw[5],pw[10])]],[200,156,156]),
Paragraph('Low confidence. PCBWay buys parts to order and quotes each job. Its site advertises a $29 assembly promotion, and other pages show $88. The low end uses $29 and parts at 1.5 times LCSC, the high end $150 and 2.5 times.',b),
Paragraph('On top of either',h2)]+B('<b>Shipping:</b> about $20 to $40 by courier, estimated.','<b>US import duty:</b> not included. It changes often and shows at checkout.','<b>Enclosure:</b> 3D-printed ASA or PETG, a few dollars of plastic. Use plastic, not metal, or the Bluetooth antenna is blocked. Avoid PLA on a dash.','<b>Minimums:</b> 5 boards at JLCPCB for bare boards, with as few as 2 assembled. Assembling 2 of 5 cuts the parts bill for a first run.')
s+=[Paragraph('My pick',h2),Paragraph(f'JLCPCB, 5 boards. Plan on roughly {m(e5+20)} to {m(s5+40)} delivered, before duty. Confidence is moderate: the fixed fees are solid, and the Economic or Standard line is the main swing.',b),
Paragraph('Bring-up tests',h1)]+B('<b>Power, no radio:</b> feed 12 V, expect 3.3 V. Swap the leads, expect nothing and no damage. Dip to 6 V, expect no reset.','<b>Loopback:</b> join DB9 pins 2 and 3 and type from the phone. Every character comes back once.','<b>Radio:</b> plug straight into the PG-5G with no adapter. If nothing comes back, move R9 and R10 to the X pads.','<b>Walk away:</b> out of range and back 10 times, no resets.','<b>Radio restart:</b> power-cycle the 710 ten times. KISS must return by itself each time. Repeat with auto KISS off to see the difference.','<b>On air:</b> send an APRS message from Atlas and get the ACK, as on December 15.')
s+=[Paragraph('Still open',h1)]+B('<b>The exact firmware in the truck:</b> Franks Dual 0.2 is a relative, maybe not the same build. Rev A does not depend on it.','<b>Firmware bench test</b> on a spare ESP32.','<b>The case:</b> version 1 is drawn but not printed yet. Print one and try it with a real board.')
s+=[Paragraph('Sources',h2),Paragraph('TI LMR51610 datasheet and product page; LCSC and JLCPCB part pages; Sunlord SWPA datasheet; JLCPCB assembly price page; PCBWay home and assembly pages; KiCad footprint library; hessu BLE KISS specification; Franks Dual 0.2 Bench source; trinityos.com D710 TNC notes; outpostpm.org D710 note; springfield-ham-radio ham-radio-ui pull request 200; JP\'s design brief, Radio Atlas build log and Radio Atlas code 17 source.',sm)]
mk('back.pdf',s)
subprocess.check_call(['pdfunite','front.pdf','schem.pdf','back.pdf','Franks_rev_A_design_package.pdf'])
shutil.copy('Franks_rev_A_design_package.pdf',out)
open(out+'/README.txt','w').write('''Franks rev A, 2026-12-16
Franks_rev_A_design_package.pdf  read this first
Franks_rev_A_Gerbers.zip         upload this one as the board file
Franks_BOM_v2.csv            parts list
Franks_CPL_v2.csv                part positions
Franks_netlist.net               KiCad-style netlist
franks_fw/                       Arduino sketch
Board: 95 x 58 mm (3.7 x 2.3 in), 2 layers, 1.6 mm, 0.2 mm minimum spacing, 0.3 mm smallest drill
''')
shutil.copy('pcb/Franks_CPL_JLCPCB.csv',out+'/Franks_CPL_v2.csv')
with zipfile.ZipFile(out+'/Franks_rev_A_Gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob('pcb/gerber/*')): z.write(f,os.path.basename(f))
with zipfile.ZipFile('Franks_rev_A.zip','w',zipfile.ZIP_DEFLATED) as z:
    for r,_,fs in os.walk(out):
        for f in fs: z.write(os.path.join(r,f))
