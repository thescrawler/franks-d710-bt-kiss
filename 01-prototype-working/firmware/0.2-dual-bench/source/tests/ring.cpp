#include "../FranksDual/ByteRing.h"
#include <cassert>
#include <cstdio>
#include <cstring>
int main(){
 ByteRing<8> b;
 const uint8_t raw[]={0xc0,0x00,0xdb,0xdc,0xdb,0xdd,0x01,0xc0}, tail[]={0xff,0xc0};
 uint8_t out[8]={};
 assert(b.take(out,8)==0 && b.put(raw,8) && !b.put(tail,2) && b.size()==8);
 assert(b.take(out,5)==5 && memcmp(raw,out,5)==0);
 assert(b.put(tail,2) && b.take(out,8)==5 && memcmp(out,raw+5,3)==0 && memcmp(out+3,tail,2)==0);
 assert(b.put(raw,3));b.clear();assert(!b.size()&&b.take(out,8)==0);
 puts("Binary bytes / overflow unchanged / ring wrap / session flush: PASS");
}
