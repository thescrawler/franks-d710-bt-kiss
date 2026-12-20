// SPDX-License-Identifier: MIT
// Franks 0.1 — ESP32 Classic SPP <-> transparent 9600 8N1 UART.
#include <Arduino.h>
#include <BluetoothSerial.h>
#include <esp_gap_bt_api.h>
#if !defined(CONFIG_BT_ENABLED) || !defined(CONFIG_BLUEDROID_ENABLED) || !defined(CONFIG_BT_SPP_ENABLED)
#error Select an original ESP32 board with Classic Bluetooth SPP enabled.
#endif

#ifndef FRANKS_HW_FLOW
#define FRANKS_HW_FLOW 0  // Set to 1 ONLY if both RS-232 control paths are populated.
#endif
constexpr int RxPin=16, TxPin=17, CtsPin=26, RtsPin=25, PairPin=27;
constexpr unsigned long PairWindow=90000UL;
constexpr size_t Block=64;
BluetoothSerial bt;
uint8_t toBt[Block], toRadio[Block];
size_t btPos=0, btLen=0, radioPos=0, radioLen=0;
uint32_t pairStart=0, retryScan=0;
bool opened=false, buttonHeld=false, connectedBefore=false;
int scanApplied=-1;

void setup() {
  pinMode(PairPin, INPUT_PULLUP);
  Serial.begin(115200);
  Serial2.setRxBufferSize(1024);
  Serial2.begin(9600, SERIAL_8N1, RxPin, TxPin);
#if FRANKS_HW_FLOW
  if (!Serial2.setPins(RxPin, TxPin, CtsPin, RtsPin) ||
      !Serial2.setHwFlowCtrlMode(UART_HW_FLOWCTRL_CTS_RTS, 64)) {
    Serial.println("RTS/CTS setup failed; bridge disabled.");
    while (true) delay(1000);
  }
#endif
  if (!bt.begin("Franks-710")) {
    Serial.println("SPP startup failed; bridge disabled.");
    while (true) delay(1000);
  }
}

void loop() {
  const uint32_t now=millis();
  const bool held=digitalRead(PairPin)==LOW;
  if (held && !buttonHeld) { opened=true; pairStart=now; }
  buttonHeld=held;
  const bool pairing=opened && uint32_t(now-pairStart)<PairWindow;
  if (!pairing) opened=false;
  if (scanApplied!=int(pairing) && int32_t(now-retryScan)>=0) {
    const auto mode=pairing ? ESP_BT_GENERAL_DISCOVERABLE : ESP_BT_NON_DISCOVERABLE;
    if (esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, mode)==ESP_OK) scanApplied=int(pairing);
    retryScan=now+200;
  }
  const bool connected=bt.hasClient();
  if (!connected) {
    btPos=btLen=radioPos=radioLen=0;
    // Do not replay packets or commands queued during a disconnection.
    for (size_t i=0; i<Block && Serial2.available(); ++i) Serial2.read();
    for (size_t i=0; i<Block && bt.available(); ++i) bt.read();
    connectedBefore=false;
    delay(1);
    return;
  }
  if (!connectedBefore) { btPos=btLen=radioPos=radioLen=0; connectedBefore=true; }

  if (radioPos==radioLen) {
    radioPos=radioLen=0;
    while (radioLen<Block && bt.available()) {
      int b=bt.read(); if (b<0) break;
      toRadio[radioLen++]=uint8_t(b);
    }
  }
  int freeBytes=Serial2.availableForWrite();
  if (radioPos<radioLen && freeBytes>0) {
    size_t n=radioLen-radioPos;
    if (n>size_t(freeBytes)) n=size_t(freeBytes);
    radioPos+=Serial2.write(toRadio+radioPos,n);
  }

  if (btPos==btLen) {
    btPos=btLen=0;
    while (btLen<Block && Serial2.available()) {
      int b=Serial2.read(); if (b<0) break;
      toBt[btLen++]=uint8_t(b);
    }
  }
  if (btPos<btLen) btPos+=bt.write(toBt+btPos,btLen-btPos);
  delay(1);
}
