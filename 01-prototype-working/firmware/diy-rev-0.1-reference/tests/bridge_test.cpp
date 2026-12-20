#include <cassert>
#include "../firmware/Franks/Franks.ino"

int main() {
  setup();
  assert(Serial2.flow==(FRANKS_HW_FLOW!=0));
  loop(); assert(discoveryMode==ESP_BT_NON_DISCOVERABLE);
  t+=200; button=LOW; loop();
  assert(discoveryMode==ESP_BT_GENERAL_DISCOVERABLE);
  button=1; t+=90001; loop();
  assert(discoveryMode==ESP_BT_NON_DISCOVERABLE);
  bt.linked=true; bt.window=3; Serial2.window=5;
  std::vector<uint8_t> uplink, downlink;
  for(int i=0;i<260;++i){uplink.push_back(uint8_t(i));downlink.push_back(uint8_t(256-i));}
  bt.rx.assign(uplink.begin(),uplink.end());
  Serial2.rx.assign(downlink.begin(),downlink.end());
  for(int i=0;i<100;++i)loop();
  assert(Serial2.tx==uplink); assert(bt.tx==downlink);
  // A chunk blocked in each direction is abandoned when the SPP link drops.
  bt.window=Serial2.window=0;
  bt.rx={10,20}; Serial2.rx={30,40}; loop();
  bt.linked=false; loop();
  assert(btPos==0&&btLen==0&&radioPos==0&&radioLen==0);
  bt.linked=true; bt.window=Serial2.window=64; loop();
  assert(Serial2.tx==uplink&&bt.tx==downlink);
  bt.rx={0,0xc0,0xdb,0xff}; Serial2.rx={0x1c,0x00}; loop();
  assert(Serial2.tx.back()==0xff && bt.tx.back()==0x00);
}
