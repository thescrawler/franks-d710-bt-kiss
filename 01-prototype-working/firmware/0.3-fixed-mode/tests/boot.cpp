#include <initializer_list>
#include "../source/FranksDual/BootMode.h"
int main() {
  static_assert(selectMode(false,false,true)==CLASSIC_SPP,"Android jumper-free");
  static_assert(selectMode(false,false,false)==BLE_KISS,"iPhone jumper-free");
  static_assert(selectMode(false,true,true)==BLE_KISS,"Android override");
  static_assert(selectMode(false,true,false)==CLASSIC_SPP,"iPhone override");
  for(bool classic : {false,true})
    for(bool overrideMode : {false,true})
      if(selectMode(true,overrideMode,classic)!=USB_SETUP)return 1;
}
