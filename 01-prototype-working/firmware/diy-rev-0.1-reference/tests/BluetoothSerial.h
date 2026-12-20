#pragma once
#include "Arduino.h"
struct BluetoothSerial:StreamStub {
 bool linked=false;
 bool begin(const char*) { return true; }
 bool hasClient() const {return linked;}
};
