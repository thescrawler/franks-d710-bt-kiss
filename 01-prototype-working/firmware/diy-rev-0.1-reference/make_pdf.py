from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape
p='output/Franks_DIY_Build_Guide_Rev_0.1.pdf'
c=canvas.Canvas(p,pagesize=(612,792)); c.setTitle('Franks | DIY Build Guide | Rev 0.1')
ink='#162C35'; muted='#465B63'; teal='#007D72'; pale='#E4F4F0'; line='#C8D8D7'; amber='#FFF1CB'
def fill(k):c.setFillColor(HexColor(k))
def label(s,x,y,size=10,font='Helvetica',color=ink):
 fill(color);c.setFont(font,size);c.drawString(x,y,s)
def para(s,x,y,w=522,size=11,lead=15,color=ink):
 t=Paragraph(s,ParagraphStyle('p',fontName='Helvetica',fontSize=size,leading=lead,textColor=HexColor(color)))
 _,h=t.wrap(w,999);t.drawOn(c,x,y-h);return y-h
def box(x,y,w,h,k):
 fill(k);c.roundRect(x,y,w,h,8,stroke=0,fill=1)
def page(n,tag,title,sub):
 fill(ink);c.rect(0,660,612,132,fill=1,stroke=0)
 label('FRANKS  /  OPEN DIY HARDWARE',45,756,10,'Helvetica-Bold','#8BE0D2')
 label(tag,45,731,11,'Helvetica-Bold','#B4C8CB')
 label(title,45,690,33,'Helvetica-Bold','#FFFFFF')
 para(sub,45,639,size=11,lead=14)
 c.setStrokeColor(HexColor(line));c.line(45,48,567,48)
 label('REV 0.1   /   TM-D710GA   /   DIY REFERENCE, NOT A TESTED RELEASE',45,31,8,'Helvetica-Bold',muted)
 label(f'{n}  /  3',541,31,8,'Helvetica-Bold',muted)
def heading(s,y):
 label(s,45,y,15,'Helvetica-Bold',teal)
def item(n,title,detail,y):
 box(45,y-9,28,25,pale);label(n,54,y,11,'Helvetica-Bold',teal);label(title,83,y,13,'Helvetica-Bold')
 return para(detail,83,y-8,482,10.8,14)-26
def rows(data,x,y,ws,rh=28):
 for i,row in enumerate(data):
  fill(ink if i==0 else ('#F0F6F5' if i%2 else '#FFFFFF'));c.rect(x,y-rh,sum(ws),rh,stroke=0,fill=1)
  xx=x
  for txt,w in zip(row,ws):
   label(txt,xx+8,y-rh+9,9.15,'Helvetica-Bold' if i==0 else 'Helvetica','#FFFFFF' if i==0 else ink);xx+=w
  y-=rh
 return y
def doclink(label_,url,y):
 para(f'<link href="{escape(url)}" color="{teal}"><u>{escape(label_)}</u></link>',45,y,522,9,12)
page(1,'01   /   BUILD','The three-wire bridge','A Bluetooth Classic serial link between Android and the built-in TNC. No audio, mic tap, DB9 stack or extra TNC.')
for x,title,sub in [(45,'ANDROID','Bluetooth Classic SPP'),(222,'ESP32 + MAX3232E','UART to RS-232'),(399,'KENWOOD HEAD','8-pin COM jack only')]:
 box(x,544,168,52,pale);label(title,x+10,576,12,'Helvetica-Bold',teal);label(sub,x+10,559,10)
for x in [213,390]:
 c.setStrokeColor(HexColor(teal));c.line(x,570,x+9,570)
heading('Wire signal to signal, not label to label',513)
rows([('ESP32 / board','TI MAX3232E path','Kenwood head COM'),
 ('GPIO17  UART TX','DIN1 11  >  DOUT1 14','Pin 5  RXD  (into Kenwood)'),
 ('GPIO16  UART RX','ROUT1 12  <  RIN1 13','Pin 3  TXD  (out of Kenwood)'),
 ('Common GND','GND pin 15','Pin 4  signal ground'),
 ('3.3 V regulated','VCC pin 16','No power connection'),
 ('GPIO27 to GND switch','Pairing window button','No connection')],45,492,[166,177,179])
para('Use an original <b>ESP32-WROOM-32E development board</b>, a 3.3 V RS-232 breakout and a verified mini-DIN-8 pigtail. Power the dev board through its USB port. The ESP32 GPIOs never see raw RS-232 voltage.',45,301)
box(45,177,522,63,amber)
para('<b>Do not wire by plug color or a mirrored jack picture.</b> Verify your pigtail at the male mating face. On this build the radio data pair is already crossed by function. Do not add another crossover to a direct pigtail.',57,229,498,10.5,14)
para('<b>What actually passed:</b> the separate HC-06/HW-044 adapter paired and looped back through its DB9. Meter readings verified the corrected crossover. This ESP32 version and the live TNC link are still unverified.',45,151,size=10.5,lead=14)
c.showPage()
page(2,'02   /   HARDWARE','One-box reference','Build the module version first. The editable net schedule and parts list are in the ZIP.')
heading('Optional: real RTS/CTS',592)
rows([('Kenwood head COM','TI MAX3232E second channel','ESP32'),
 ('Pin 1 RTS out','RIN2 8  >  ROUT2 9','GPIO26  CTS in'),
 ('Pin 2 CTS in','DOUT2 7  <  DIN2 10','GPIO25  RTS out')],45,577,[166,177,179])
para('Fit both control paths before setting <b>FRANKS_HW_FLOW=1</b>. The sketch ships with it off. Start with the three data/ground conductors. If the radio stalls, test flow control rather than assuming that a jumper is required. Pins 6-8 stay disconnected.',45,475)
heading('If you lay out your own board',405)
y=item('1','Use ordinary 5 V USB-C power','On a custom USB-C sink, give CC1 and CC2 their own 5.1 kΩ pull-downs. Provide input protection, ESD protection and a 3.3 V regulator sized for ESP32 bursts. Never connect truck battery voltage directly.',374)
y=item('2','Follow the chip reference circuits','Use the TI 3.3 V charge-pump and bypass circuit with the five 100 nF capacitors listed in the net schedule. Follow Espressif’s antenna keep-out, EN/BOOT and power guidance. Keep the antenna away from the cable clamp and metal.',y)
y=item('3','Make the connections stay put','Use a clamped pigtail and an insulated enclosure. USB-C is power on the custom reference design; keep an ESP32 programming header. No production PCB, Gerbers, vehicle qualification or EMC approval are claimed here.',y)
doclink('TI MAX3232E data sheet and typical circuit','https://www.ti.com/lit/ds/symlink/max3232e.pdf',112)
doclink('Espressif module data sheet','https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf',91)
c.showPage()
page(3,'03   /   VERIFY','Make it earn the case','Flash the supplied Arduino sketch on an original ESP32 with Classic SPP. One test at a time.')
y=item('1','Meter the loose harness','With power off: COM 5 to DOUT1, COM 3 to RIN1, and COM 4 to ground should read like touching the probes together. Check that the three nets aren’t shorted to each other.',588)
y=item('2','Loop back before connecting the radio','Join RS-232 out and in at the unplugged harness end. Tap the pairing button, connect to Franks-710 and send TEST in a serial terminal with local echo off. It must return unchanged. Remove the loop and confirm it stops.',y)
y=item('3','Get the actual 710GA TNC talking','Set Menu 929 to 9600 and choose the packet band in 930. Use PACKET12 for 1200 baud on air. In APRSdroid use TNC (KISS) / Bluetooth SPP. A reported GA setup used KISS ON then RESTART on separate lines and a 500 ms initialization delay.',y)
y=item('4','Keep GPS and RF tests separate','For packet use, leave Menu 500 COM OUTPUT off and let APRSdroid use the phone’s GPS. The GA can send NMEA from its built-in GPS, but simultaneous use with KISS isn’t verified. The separate GPS jack isn’t needed.',y)
y=item('5','Verify before anyone calls it finished','Confirm received traffic, an authorized two-way exchange, normal B-side voice, reconnect after power cycling, and WoAD if claimed. Check that power and Bluetooth do not cause receive noise or replay old serial data.',y)
para('<b>Firmware check:</b> Host tests passed for binary bytes, partial writes, pairing timer and disconnect behavior in both configurations. ESP32 compilation and hardware testing remain open.',45,y+12,size=9.5,lead=12)
doclink('Kenwood TM-D710G instruction manual and menus','https://www.kenwood.com/usa/Support/pdf/TM-D710G_English.pdf',100)
doclink('D710GA owner report: APRSdroid and PACKET12','https://kenwood-radios.groups.io/g/TM-D710-and-TM-V71/topic/aprsdroid_710ga_packet12/104735660',83)
c.showPage();c.save()
