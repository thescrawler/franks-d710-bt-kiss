#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#define RTC_NOINIT_ATTR
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define LOW 0
#define HIGH 1
#define SERIAL_8N1 0
struct String:std::string{using std::string::string;String(){}String(const std::string&s):std::string(s){}int indexOf(char c){auto p=find(c);return p==npos?-1:(int)p;}String substring(int a,int b=-1){return substr(a,b<0?npos:b-a);}long toInt(){return atol(c_str());}};
uint32_t millis();void delay(int);void pinMode(int,int);void digitalWrite(int,int);int digitalRead(int);uint32_t analogReadMilliVolts(int);
struct HardwareSerial{void begin(int,int=0,int=0,int=0);void setRxBufferSize(int);int available();int read();int availableForWrite();size_t write(uint8_t);void print(const char*);void println(const char*);int printf(const char*,...)__attribute__((format(printf,2,3)));void flush();};
extern HardwareSerial Serial,Serial2;
struct Esp{void restart();};extern Esp ESP;
typedef int esp_err_t;
#define ESP_OK 0
bool setCpuFrequencyMhz(uint32_t);
struct portMUX_TYPE{int a;};
#define portMUX_INITIALIZER_UNLOCKED {0}
void portENTER_CRITICAL(portMUX_TYPE*);void portEXIT_CRITICAL(portMUX_TYPE*);
#define INPUT_PULLDOWN 3
