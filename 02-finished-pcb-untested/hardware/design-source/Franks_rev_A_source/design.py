import math
# ref,(value,mpn,lcsc,src,pkg,joints,price10,ext,fit,sheet,pins{num:(name,net)})
P={}
def add(ref,val,mpn,lcsc,src,pkg,price,ext,sheet,pins,fit=True,desc=''):
    assert ref not in P; P[ref]=dict(ref=ref,val=val,mpn=mpn,lcsc=lcsc,src=src,pkg=pkg,price=price,ext=ext,sheet=sheet,pins=pins,fit=fit,desc=desc)
def two(ref,val,mpn,lcsc,src,pkg,price,ext,sheet,a,b,fit=True,na='1',nb='2',desc=''):
    add(ref,val,mpn,lcsc,src,pkg,price,ext,sheet,{'1':(na,a),'2':(nb,b)},fit,desc)
L='live'; M='confirm'
def R(ref,val,c,s,a,b,fit=True,desc='',ext=False): two(ref,val,f'{val} 1% 0603',c,M,'R0603',0.005 if not ext else .02,ext,s,a,b,fit,desc=desc)
def C(ref,val,mpn,c,pkg,pr,ext,s,a,b,desc=''): two(ref,val,mpn,c,M,pkg,pr,ext,s,a,b,desc=desc)
G='GND'
# power
add('J1','12V IN 5.08mm screw','WJ500V-5.08-2P','C8465','live','TB-5.08-2P',.15,True,'Power',{'1':('+12V','VIN_RAW'),'2':('GND',G)},desc='12 V input')
two('F1','1A 63V fuse','0437001.WR','C99537',L,'F1206',.20,True,'Power','VIN_RAW','VIN_F',desc='Board fuse')
two('D1','SMBJ33CA','SMBJ33CA','C83325',L,'SMB',.12,True,'Power','VIN_F',G,desc='Surge clamp, bidirectional')
two('D2','SS210 100V 2A','SS210','C14996',L,'SMA',.04,False,'Power','VIN_F','VBUCK',na='A',nb='K',desc='Reverse polarity / OR diode')
two('D3','SS210 100V 2A','SS210','C14996',L,'SMA',.04,False,'Power','VBUS','VBUCK',na='A',nb='K',desc='USB OR diode')
C('C1','100uF 63V','RVT1J101M1010','C28241','CAP-D10',.15,True,'Power','VBUCK',G,'Bulk, rides through dips')
for r in('C2','C3'):C(r,'2.2uF 100V','1210B225K101CT','C338133','C1210',.15,True,'Power','VBUCK',G,'Buck input')
C('C4','100nF 100V','CL21B104KCFNNNE','C28233','C0805',.036,True,'Power','VBUCK',G,'Buck input HF')
add('U1','LMR51610XDBVR','LMR51610XDBVR','C20539658',L,'SOT-23-6',.524,True,'Power',{'5':('VIN','VBUCK'),'4':('EN','VBUCK'),'2':('GND',G),'1':('CB','CB'),'6':('SW','SW'),'3':('FB','FB')},desc='65 V 1 A buck, 3.3 V out')
C('C5','100nF','X7R 0603 100 nF 50 V','C14663','C0603',.005,False,'Power','CB','SW','Bootstrap')
two('L1','22uH','SWPA6045S220MT','C83454',L,'IND-6x6',.20,True,'Power','SW','3V3',desc='Buck inductor')
for r in('C6','C7'):C(r,'22uF 25V','X5R 1206 22 uF 25 V','C12891','C1206',.05,False,'Power','3V3',G,'Buck output')
R('R1','69.8k','C137689','Power','3V3','FB',ext=True,desc='Feedback top'); R('R2','22.1k','C2960862','Power','FB',G,ext=True,desc='Feedback bottom')
R('R3','100k','C25803','Power','VBUCK','VSENSE',desc='Input volts sense'); R('R4','10k','C25804','Power','VSENSE',G,desc='Input volts sense')
C('C8','100nF','X7R 0603 100 nF 50 V','C14663','C0603',.005,False,'Power','VSENSE',G,'Sense filter')
# mcu
u2={1:('GND',G),2:('3V3','3V3'),3:('EN','EN'),4:('IO36',None),5:('IO39',None),6:('IO34','VSENSE'),7:('IO35',None),8:('IO32','USB32'),9:('IO33','MODE33'),10:('IO25','RTS_OUT'),11:('IO26','RTS_SENSE'),12:('IO27','STRAP27'),13:('IO14','LED_BT'),14:('IO12',None),15:('GND',G),16:('IO13','LED_LINK'),23:('IO15',None),24:('IO2',None),25:('IO0','IO0'),26:('IO4','LED_FLT'),27:('IO16','RADIO_RX'),28:('IO17','RADIO_TX'),29:('IO5',None),30:('IO18','LED_RX'),31:('IO19','LED_TX'),33:('IO21',None),34:('RXD0','U0RX'),35:('TXD0','U0TX'),36:('IO22',None),37:('IO23','KISS_JP'),38:('GND',G),39:('PAD',G)}
for i in(17,18,19,20,21,22,32):u2[i]=('NC',None)
add('U2','ESP32-WROOM-32E-N4','ESP32-WROOM-32E-N4','C701341',L,'WROOM-32E',3.2826,True,'ESP32',{str(k):u2[k] for k in sorted(u2)},desc='MCU, Bluetooth Classic')
C('C9','22uF 25V','X5R 1206 22 uF 25 V','C12891','C1206',.05,False,'ESP32','3V3',G,'Module bulk')
C('C10','100nF','X7R 0603 100 nF 50 V','C14663','C0603',.005,False,'ESP32','3V3',G,'Module HF')
R('R5','10k','C25804','ESP32','3V3','EN',desc='EN pull-up'); C('C11','1uF','X5R 0603 1 uF 50 V','C15849','C0603',.01,False,'ESP32','EN',G,'EN delay')
R('R6','10k','C25804','ESP32','3V3','IO0',desc='BOOT pull-up')
for r,n,d in(('SW1','EN','RESET'),('SW2','IO0','BOOT / KISS check / pair')):two(r,d.split()[0],'TS-1187A-B-A-B','C318884',M,'SW-5.1',.02,False,'ESP32',n,G,desc=d)
R('R18','1k','C21190','ESP32','STRAP27',G,desc='GPIO27 low = TX enabled in the Franks Dual firmware')
two('JP5','open = auto KISS on','copper solder jumper','','none','SJ2',0,False,'ESP32','KISS_JP',G,fit=False,desc='Solder closed to turn auto KISS off')
two('JP6','open = iPhone','copper solder jumper','','none','SJ2',0,False,'ESP32','MODE33',G,fit=False,desc='Only for the Franks Dual firmware: closed = Android')
two('JP7','open = off','copper solder jumper','','none','SJ2',0,False,'ESP32','USB32',G,fit=False,desc='Only for Franks Dual firmware: closed = USB setup mode')
for i,(r,col,c,n,d) in enumerate((('LED1','green','C965804','3V3','PWR'),('LED2','green','C965804','LED_LINK','BT LINK'),('LED3','green','C965804','LED_BT','BT DATA'),('LED4','green','C965804','LED_RX','RADIO RX'),('LED5','green','C965804','LED_TX','RADIO TX'),('LED6','red','C2286','LED_FLT','FAULT'))):
    R(f'R{19+i}','1k','C21190','ESP32',n,f'L{i+1}A',desc='LED resistor'); two(r,d,f'0603 {col} LED',c,M,'LED0603',.015,False,'ESP32',f'L{i+1}A',G,na='A',nb='K',desc=f'{d} ({col})')
# rs232
add('U3','SP3232EEN-L/TR','SP3232EEN-L/TR','C9378',L,'SOIC-16',.3236,True,'Radio',{'1':('C1+','C1P'),'3':('C1-','C1M'),'4':('C2+','C2P'),'5':('C2-','C2M'),'2':('V+','VPOS'),'6':('V-','VNEG'),'11':('T1IN','RADIO_TX'),'10':('T2IN','RTS_OUT'),'12':('R1OUT','RADIO_RX'),'9':('R2OUT','RTS_SENSE'),'14':('T1OUT','T1OUT'),'7':('T2OUT','T2OUT'),'13':('R1IN','R1IN'),'8':('R2IN','R2IN'),'16':('VCC','3V3'),'15':('GND',G)},desc='RS-232 transceiver, MAX3232 pinout')
for r,a,b,d in(('C12','C1P','C1M','Charge pump'),('C13','C2P','C2M','Charge pump'),('C14','VPOS',G,'Charge pump'),('C15','VNEG',G,'Charge pump'),('C16','3V3',G,'Supply')):C(r,'100nF','X7R 0603 100 nF 50 V','C14663','C0603',.005,False,'Radio',a,b,d)
R('R7','10k','C25804','Radio','3V3','RADIO_TX',desc='Keeps radio line idle while ESP32 boots'); R('R8','10k','C25804','Radio','3V3','RTS_OUT',desc='Idle pull-up')
R('R9','100','C22775','Radio','DB2','R1IN',desc='"S" default: radio TX in'); R('R10','100','C22775','Radio','DB3','T1OUT',desc='"S" default: radio RX out')
R('R11','100','C22775','Radio','DB2','T1OUT',False,'"X" swap position'); R('R12','100','C22775','Radio','DB3','R1IN',False,'"X" swap position')
R('R13','0','C21189','Radio','DB7','DB8',desc='7-8 loop, as on Franks today')
R('R14','4.7k','C23162','Radio','DB8','R2IN',desc='Listens to radio RTS')
R('R15','100','C22775','Radio','DB7','T2OUT',False,'RTS drive, only with R13 removed'); R('R16','4.7k','C23162','Radio','DB7','R2IN',False,'RTS/CTS swap'); R('R17','100','C22775','Radio','DB8','T2OUT',False,'RTS/CTS swap, only with R13 removed')
add('J2','DB9 MALE','DS1037-09MNAKT74-0CC','C75750',L,'DB9-M-RA',.4053,True,'Radio',{'2':('2 from radio','DB2'),'3':('3 to radio','DB3'),'5':('5 GND',G),'7':('7','DB7'),'8':('8','DB8'),'1':('1',None),'4':('4',None),'6':('6',None),'9':('9',None),'SH':('SHELL',G)},desc='Male DB9, right angle, jack screws')
# usb
add('J3','USB-C','TYPE-C-31-M-12','C165948',M,'USBC-16P',.18,True,'USB',{'A4B9':('VBUS','VBUS'),'A1B12':('GND',G),'A5':('CC1','CC1'),'B5':('CC2','CC2'),'A6B6':('D+','USB_DP'),'A7B7':('D-','USB_DM'),'SH':('SHELL',G)},desc='Flashing and debug only')
R('R25','5.1k','C23186','USB','CC1',G,desc='USB-C sink'); R('R26','5.1k','C23186','USB','CC2',G,desc='USB-C sink')
add('D4','USBLC6-2SC6','USBLC6-2SC6','C7519',M,'SOT-23-6',.12,True,'USB',{'1':('IO1','USB_DP'),'3':('IO2','USB_DM'),'5':('VBUS','VBUS'),'6':('IO1','USB_DP'),'4':('IO2','USB_DM'),'2':('GND',G)},desc='USB ESD')
add('U4','CH340C','CH340C','C7464026',L,'SOIC-16',.4586,True,'USB',{'5':('D+','USB_DP'),'6':('D-','USB_DM'),'16':('VCC','3V3'),'4':('V3','3V3'),'1':('GND',G),'2':('TXD','U0RX'),'3':('RXD','U0TX'),'13':('DTR#','DTR'),'14':('RTS#','RTS'),'7':('NC',None),'8':('NC',None),'9':('CTS#',None),'10':('DSR#',None),'11':('RI#',None),'12':('DCD#',None),'15':('R232',None)},desc='USB serial')
C('C17','100nF','X7R 0603 100 nF 50 V','C14663','C0603',.005,False,'USB','3V3',G,'CH340C supply')
R('R27','10k','C25804','USB','DTR','Q1B',desc='Auto reset'); R('R28','10k','C25804','USB','RTS','Q2B',desc='Auto reset')
for q,b,e,c in(('Q1','Q1B','RTS','EN'),('Q2','Q2B','DTR','IO0')):add(q,'MMBT3904','MMBT3904','C20526',M,'SOT-23',.01,False,'USB',{'1':('B',b),'2':('E',e),'3':('C',c)},desc='Auto reset')

CHECK=set()
for _p in P.values():
    if _p['lcsc'] and _p['lcsc'] not in CHECK: _p['src']='live'
nets={}
for p in P.values():
    for n,(nm,net) in p['pins'].items():
        if net: nets.setdefault(net,[]).append((p['ref'],n))
for n,l in nets.items():
    assert len(l)>=2,(n,l)
fit=[p for p in P.values() if p['fit']]
fn={}
for p in fit:
    for n,(nm,net) in p['pins'].items():
        if net: fn.setdefault(net,set()).add(p['ref'])
for n,l in fn.items():
    if len(l)<2: print('single-ended as fitted (expected for RTS drive):',n,l)
assert 'T2OUT' in fn
# defaults: straight DTE wiring, nothing driven onto the 7-8 loop
def joined(a,b,seen=None):
    seen=seen or {a}
    if a==b:return True
    for p in fit:
        if p['ref'][0]=='R' and len(p['pins'])==2:
            x=[v[1] for v in p['pins'].values()]
            if a in x:
                o=x[1-x.index(a)]
                if o not in seen and o not in('GND','3V3'):
                    seen.add(o)
                    if joined(o,b,seen):return True
    return False
assert joined('DB2','R1IN') and joined('DB3','T1OUT') and joined('DB7','DB8') and not joined('DB7','T2OUT') and not joined('DB2','T1OUT')
vout=.8*(1+69.8/22.1)
if __name__=='__main__':
    print(len(P),'parts',len(fit),'fitted',len(nets),'nets; Vout %.3f'%vout, 'fc sense max %.2fV at 33V'%(33/11))
