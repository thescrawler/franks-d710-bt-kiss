#include "../source/FranksDual/AutoKiss.h"
#include <assert.h>
#include <iostream>
#include <string>

struct Rig {
  AutoKiss kiss;
  uint32_t now=10000,last=0;
  bool armed=true,room=true;
  std::string tx;
  void tick(unsigned count) {
    for(unsigned i=0;i<count;++i){
      ++now;
      int b=kiss.next(now,armed,room);
      if(b>=0){
        assert(!last || now-last>=20);
        assert(armed&&room);
        last=now;tx+=char(b);
      }
    }
  }
  void rx(const std::string& s) {
    for(unsigned char c:s){kiss.rx(c,now);tick(1);}
  }
  void startup(){
    rx("\r\nbbRAM loaded with defaults\a\r\nKenwood Radio Modem\r\n"
       "AX.25 Level 2 Version 2.0\r\nRelease 09/Mar/11 3Chip ver 1.02\r\n"
       "Checksum $1859\r\ncmd:DA 261215081632\r\ncmd:HB 1200\r\n"
       "HBAUD   was 1200\r\ncmd:");
  }
  void boots(){
    startup();
    tick(370); assert(tx=="KISS ON\r");
    rx("KISS  was OFF\r\ncmd:");
    tick(350); assert(tx=="KISS ON\rKISS\r");
    rx("KISS\r\nKISS   ON\r\ncmd:");
    tick(380); assert(tx=="KISS ON\rKISS\rRESTART\r");
    assert(kiss.busy());
    rx(std::string("\xc0\x00\x11\xc0",4));
    tick(1250); assert(!kiss.busy());
    tick(9000); assert(tx=="KISS ON\rKISS\rRESTART\r");
    tx.clear();
  }
};

int main(){
  Rig a;
  a.boots();a.boots(); // radio restarts while Franks stays up
  Rig b;
  b.rx("cmd:");b.tick(8500);assert(b.tx.empty());
  b.rx(std::string("\xc0\x00",2)); b.startup();b.rx(std::string("\xc0",1));
  b.tick(1000);assert(b.tx.empty()); // packet bytes never trigger command mode
  Rig c;c.armed=false;c.startup();c.tick(9000);assert(c.tx.empty()&&!c.kiss.busy());
  Rig d;d.startup();d.tick(370);assert(d.tx=="KISS ON\r");
  d.rx("KISS  was OFF\r\ncmd:");d.tick(350);
  d.rx("KISS\r\nKISS   OFF\r\ncmd:");d.tick(3000);
  assert(d.tx=="KISS ON\rKISS\r"&&!d.kiss.busy());
  Rig e;e.startup();e.tick(370);e.tick(3000);
  assert(e.tx=="KISS ON\r"&&!e.kiss.busy()); // no blind retry
  Rig f;f.room=false;f.startup();f.tick(300);assert(f.tx.empty()&&f.kiss.busy());
  f.room=true;f.tick(25);f.armed=false;f.tick(400);
  assert(f.tx.size()<=2&&!f.kiss.busy()); // arm cut cancels immediately
  Rig g;g.rx(std::string("\xc0\x00",2));g.tick(450);g.boots(); // truncated frame then reboot
  Rig h;h.now=UINT32_MAX-180;h.boots(); // millis wrap
  std::cout<<"PASS: boot/reboot, strict verification, 20 ms pacing, KISS/noise, disarmed, timeout, backpressure, millis wrap\n";
}
