#include "Arduino.h"
struct Preferences{bool begin(const char*,bool);String getString(const char*,const char*);uint32_t getUInt(const char*,uint32_t);bool getBool(const char*,bool);size_t putUInt(const char*,uint32_t);size_t putBool(const char*,bool);size_t putString(const char*,String);};
