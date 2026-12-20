#pragma once
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <deque>
#include <vector>
#define INPUT_PULLUP 2
#define LOW 0
#define SERIAL_8N1 0
#define UART_HW_FLOWCTRL_CTS_RTS 3
#define CONFIG_BT_ENABLED 1
#define CONFIG_BLUEDROID_ENABLED 1
#define CONFIG_BT_SPP_ENABLED 1
inline uint32_t t=0;
inline int button=1;
inline uint32_t millis(){return t;}
inline void delay(unsigned long d){t+=d;}
inline int digitalRead(int){return button;}
inline void pinMode(int,int){}
struct StreamStub {
 std::deque<uint8_t> rx; std::vector<uint8_t> tx; size_t window=64; bool flow=false;
 void setRxBufferSize(size_t){}
 void begin(unsigned long,int=0,int=-1,int=-1){}
 void println(const char*){}
 bool setPins(int,int,int,int){return true;}
 bool setHwFlowCtrlMode(int,uint8_t){flow=true; return true;}
 int available() const {return int(rx.size());}
 int availableForWrite() const {return int(window);}
 int read(){if(rx.empty())return -1; int a=rx.front();rx.pop_front();return a;}
 size_t write(const uint8_t* b,size_t n){n=std::min(window,n);tx.insert(tx.end(),b,b+n);return n;}
};
inline StreamStub Serial, Serial2;
