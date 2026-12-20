#include "../source/FranksDual/ReconnectGuard.h"
#include <assert.h>
#include <stdint.h>
#include <iostream>
int main(){
  ReconnectGuard idle;
  assert(!idle.shouldRecover(0,false,false));
  assert(!idle.shouldRecover(90000,false,false));
  ReconnectGuard ok;
  assert(!ok.shouldRecover(600,true,false));
  assert(!ok.shouldRecover(1000,false,false));
  assert(!ok.shouldRecover(3499,true,false));
  assert(!ok.shouldRecover(10000,true,false));
  assert(!ok.shouldRecover(11000,false,false));
  assert(!ok.shouldRecover(13499,false,false));
  assert(ok.shouldRecover(13500,false,false));
  ReconnectGuard overlapping;
  assert(!overlapping.shouldRecover(1000,true,false));
  assert(!overlapping.shouldRecover(1200,true,true));
  assert(!overlapping.shouldRecover(1549,false,true));
  assert(overlapping.shouldRecover(1550,false,true));
  ReconnectGuard fresh;
  assert(!fresh.shouldRecover(0,false,false));
  assert(!fresh.shouldRecover(90000000,false,false));
  ReconnectGuard wrap;
  assert(!wrap.shouldRecover(UINT32_MAX-100,true,false));
  assert(!wrap.shouldRecover(UINT32_MAX-20,false,false));
  assert(!wrap.shouldRecover(2478,false,false));
  assert(wrap.shouldRecover(2479,false,false));
  std::cout<<"PASS: quick reconnect, link timeout, overlap recovery, no idle reboot loop, clock wrap\n";
}
