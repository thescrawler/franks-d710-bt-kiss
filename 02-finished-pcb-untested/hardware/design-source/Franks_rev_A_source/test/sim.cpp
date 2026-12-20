#include "../franks_fw/kiss_restore.h"
#include <string>
#include <cstdio>
#include <cstdlib>
using namespace std;
struct Radio{bool conv=0,on=1,kiss=0,flag=0,persist=0,noreply=0,stuck=0;string line,out;int rf=0;string fr;bool inf=0;
 void cycle(bool banner){kiss=0;conv=0;if(!persist)flag=0;line="";if(banner)out+="\r\nTASCO Radio Modem\r\ncmd:";}
 void rx(uint8_t b){if(!on)return; if(kiss){if(b==0xC0){if(inf&&fr.size()){if((fr[0]&15)==0)rf++;inf=0;}else inf=1;fr="";}else if(inf)fr+=b;return;}
  if(conv){if(b=='\r')rf++;return;}
  if(b=='\n')return;
  if(b=='\r'){if(line=="CONV"){conv=1;line="";return;} out+=line+"\r\n"; if(line=="KISS")out+=noreply?"?EH\r\n":(flag?"KISS ON\r\n":"KISS OFF\r\n");
   else if(line=="KISS ON"){flag=1;}
   else if(line=="RESTART"){if(flag&&!stuck){kiss=1;line="";return;}}
   line="";out+="cmd:";
  } else line+=b;}} R;
string sentlog; static void snd(const char*s){sentlog+=s;sentlog+='|';for(;*s;s++)R.rx(*s);}
KissRestore K; uint32_t now=1000; string ph;
void run(uint32_t ms){for(uint32_t e=now+ms;now<e;now++){if(R.out.size()){uint8_t b=R.out[0];R.out.erase(0,1);if(K.radioByte(b,now))ph+=b;}K.tick(now);}}
void phone(string s){for(uint8_t b:s){K.phoneByte(b,now);R.rx(b);}}
int bad=0;void ck(const char*n,bool o){printf("%s  %s\n",o?"PASS":"FAIL",n);bad+=!o;}
void reset(){K=KissRestore();K.send=snd;R=Radio();sentlog="";ph="";}
int main(){string F="\xC0",D=F+string(1,0)+"hello"+F;
 reset();K.request(now,2000);run(8000);ck("cold start: radio put into KISS",R.kiss&&R.flag);ck("  order is KISS, KISS ON, RESTART",sentlog=="KISS\r|KISS ON\r|RESTART\r|");ck("  probe chatter kept off the phone",ph.find("OFF")==string::npos);
 sentlog="";R.cycle(1);run(8000);ck("radio power cycle with cmd: prompt: restored",R.kiss);
 sentlog="";R.cycle(0);run(130000);ck("radio power cycle, silent: restored by idle check",R.kiss);
 R.persist=1;R.cycle(1);run(8000);ck("radio answers ON but not in KISS: RESTART fixes it",R.kiss);
 sentlog="";K.request(now,0);run(5000);ck("already in KISS: probe only, no changes",sentlog=="KISS\r|"&&R.kiss);
 ck("nothing transmitted over RF so far",R.rf==0);
 ph="";R.out=D;run(100);ck("data frame passes byte-exact",ph==D);
 ph="";string T=F+string(1,0)+"x cmd: y"+F;sentlog="";R.out=T;run(8000);ck("'cmd:' inside a packet does not trigger",ph==T&&sentlog=="");
 phone(D);ck("phone frame after probe goes out once",R.rf==1);
 reset();K.request(now,3000);run(500);phone("KISS ON\r");run(50);phone("RESTART\r");run(20000);ck("app does its own init: Franks sends no KISS ON",R.kiss&&sentlog.find("KISS ON")==string::npos);
 reset();R.noreply=1;K.request(now,0);run(20000);ck("unclear reply: left alone",!R.kiss&&sentlog.find("KISS ON")==string::npos);printf("   log %zu sends\n",sentlog.size());
 reset();R.on=0;K.request(now,0);run(400000);ck("radio off: no KISS ON sent",sentlog.find("ON")==string::npos);
 reset();R.stuck=1;K.request(now,0);run(60000);ck("radio refuses KISS: stops after 3 tries, fault on",K.fault&&K.restores==3);
 reset();K.request(now,0);run(8000);for(int i=0;i<12;i++){R.cycle(1);run(8000);}ck("12 radio power cycles on a quiet channel: all restored",R.kiss&&!K.fault);
 reset();K.enabled=0;K.request(now,0);R.out="cmd:";run(9000);ck("feature off: silent",sentlog=="");
 reset();K.request(now,0);string half=F+string(1,0)+"par";phone(half);run(1000);ck("never cuts into a phone frame",sentlog=="");
 reset();K.request(now,0);run(8000);R.kiss=0;phone("CONV\r");run(400000);K.phoneDown();K.request(now,3000);run(400000);ck("TNC left in converse mode: nothing goes on the air",R.rf==0&&R.conv);
 R.cycle(1);run(8000);ck("  and a radio restart still recovers it",R.kiss);
 reset();phone("MON OFF\r");run(60000);phone("DISPLAY\r");run(60000);ck("someone using a terminal is left alone",sentlog=="");
 reset();K.request(now,3000);run(200);phone("KISS ON\r\n");run(300);phone("RESTART\r\n");run(20000);R.cycle(1);run(9000);ck("Atlas init with CRLF, then a radio restart: restored",R.kiss&&R.rf==0);
 srand(1);reset();K.enabled=0;bool ok=1;for(int i=0;i<3000;i++){string f=F+string(1,0);int l=20+rand()%300;for(int j=0;j<l;j++){uint8_t b=rand();if(b==0xC0)f+="\xDB\xDC";else if(b==0xDB)f+="\xDB\xDD";else f+=b;}f+=F;ph="";for(uint8_t b:f)if(K.radioByte(b,now))ph+=b;ok&=ph==f;}ck("3000 random frames byte-exact",ok);
 printf("%d failures\n",bad);return bad;}
