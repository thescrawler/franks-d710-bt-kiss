// SPDX-License-Identifier: MIT
// Franks 0.3.2 Reconnect bench • ESP32-D0WD + 3.3 V RS-232 transceiver.
// Exactly one transport is started per boot. No generated RF packets.
#include <Arduino.h>
#include <BluetoothSerial.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>
#include <atomic>
#include "ByteRing.h"
#include "BootMode.h"
#include "AutoKiss.h"
#include "ReconnectGuard.h"
AutoKiss autoKiss;
ReconnectGuard reconnect;

#if !defined(CONFIG_BT_ENABLED) || !defined(CONFIG_BLUEDROID_ENABLED) || !defined(CONFIG_BT_SPP_ENABLED)
#error Select original ESP32 (ESP32 Dev Module), not C3/S3/C6.
#endif
#ifndef FRANKS_HW_FLOW
#define FRANKS_HW_FLOW 0
#endif
constexpr uint8_t pinRX=16,pinTX=17,pinModeSPP=33,pinUsb=32,pinTxArm=27;
constexpr char ServiceID[]="00000001-ba2a-46c9-ae49-01b0961f68bb";
constexpr char FromPhone[]="00000002-ba2a-46c9-ae49-01b0961f68bb";
constexpr char ToPhone[]="00000003-ba2a-46c9-ae49-01b0961f68bb";
#ifndef FRANKS_DEFAULT_CLASSIC
#define FRANKS_DEFAULT_CLASSIC 1
#endif
Mode mode;
BluetoothSerial spp;
BLEServer *server;
BLECharacteristic *notifyChar;
BLE2902 *cccd;
std::atomic<bool> bleConnected{false}, bleOverflow{false}, sppFault{false};
std::atomic<uint32_t> generation{0};
std::atomic<bool> armed{false};
std::atomic<uint32_t> sppHandle{0};
portMUX_TYPE rxLock=portMUX_INITIALIZER_UNLOCKED;
ByteRing<1536> bleRx;
uint8_t upstream[64], down[64];
size_t upNext=0,upLen=0,dnNext=0,dnLen=0;

void clearBle() {
  portENTER_CRITICAL(&rxLock);bleRx.clear();portEXIT_CRITICAL(&rxLock);
}
class ServerEvents final : public BLEServerCallbacks {
  void onConnect(BLEServer* s,esp_ble_gatts_cb_param_t* p) override {
    (void)s;
    bleConnected.store(false);generation.fetch_add(1);clearBle();
    cccd->setNotifications(false);
    bleOverflow.store(false);
    bleConnected.store(true);
    // 15–30 ms preferred interval; still send only legacy-MTU chunks.
    s->updateConnParams(p->connect.remote_bda,0x0c,0x18,0,400);
  }
  void onDisconnect(BLEServer*) override {
    bleConnected.store(false);generation.fetch_add(1);clearBle();
    cccd->setNotifications(false);
    BLEDevice::startAdvertising();
  }
} events;
class Writes final : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *c) override {
    const auto data=c->getValue();
    if(data.empty()||!bleConnected.load()||!armed.load()||bleOverflow.load())return;
    portENTER_CRITICAL(&rxLock);
    bool ok=bleRx.put(reinterpret_cast<const uint8_t*>(data.data()),data.size());
    portEXIT_CRITICAL(&rxLock);
    if(!ok)bleOverflow.store(true);
  }
} writes;

void classicEvent(esp_spp_cb_event_t event,esp_spp_cb_param_t* p) {
  if(event==ESP_SPP_SRV_OPEN_EVT && p->srv_open.status==ESP_SPP_SUCCESS && p->srv_open.handle!=0) {
    uint32_t none=0;
    if(sppHandle.compare_exchange_strong(none,p->srv_open.handle)) {
      generation.fetch_add(1);
    } else if(none!=p->srv_open.handle) {
      // Arduino's SPP RX queue is shared; fail closed if a competing app ever opens a second session.
      sppFault.store(true);
    }
  } else if(event==ESP_SPP_CLOSE_EVT&&sppHandle.load()==p->close.handle) {
    sppHandle.store(0); generation.fetch_add(1);
  }
}

void setup() {
  pinMode(pinModeSPP,INPUT_PULLUP);
  pinMode(pinUsb,INPUT_PULLUP);
  pinMode(pinTxArm,INPUT_PULLUP);
  Serial.begin(115200);
  mode=selectMode(digitalRead(pinUsb)==LOW,digitalRead(pinModeSPP)==LOW,FRANKS_DEFAULT_CLASSIC!=0);
  Serial.printf("Franks 0.3.2 Reconnect bench | %s | UART2 9600 8N1\r\n",
      mode==USB_SETUP?"USB SETUP":mode==CLASSIC_SPP?"ANDROID SPP":"iOS BLE KISS");
  Serial2.setRxBufferSize(2048);
  Serial2.begin(9600,SERIAL_8N1,pinRX,pinTX);
#if FRANKS_HW_FLOW
  if(!Serial2.setPins(pinRX,pinTX,26,25)||!Serial2.setHwFlowCtrlMode(UART_HW_FLOWCTRL_CTS_RTS,64)) {
    Serial.println("Invalid flow setup; bridge not running.");
    while(true)delay(1000);
  }
#endif
  if(mode==CLASSIC_SPP) {
    spp.register_callback(classicEvent);
    if(!spp.begin("Franks-710-Classic")) {
      Serial.println("SPP start failed");while(true)delay(1000);
    }
  } else if(mode==BLE_KISS) {
    BLEDevice::init("Franks-710");
    server=BLEDevice::createServer();
    server->setCallbacks(&events);
    auto service=server->createService(ServiceID);
    auto writeChar=service->createCharacteristic(FromPhone,
        BLECharacteristic::PROPERTY_WRITE_NR|BLECharacteristic::PROPERTY_WRITE);
    notifyChar=service->createCharacteristic(ToPhone,BLECharacteristic::PROPERTY_NOTIFY);
    cccd=new BLE2902();
    notifyChar->addDescriptor(cccd);
    writeChar->setCallbacks(&writes);
    service->start();
    auto adv=BLEDevice::getAdvertising();
    adv->addServiceUUID(ServiceID);adv->setScanResponse(true);adv->setMinPreferred(0x06);
    BLEDevice::startAdvertising();
  }
}
static void drain(Stream &s,size_t max=128){for(size_t i=0;i<max&&s.available();i++)s.read();}
static size_t readBytesNow(Stream &s,uint8_t* dst,size_t max) {
  size_t i=0;
  while(i<max&&s.available()){int c=s.read();if(c<0)break;dst[i++]=uint8_t(c);}
  return i;
}
void loop() {
  static uint32_t seenGen=0,lastNotify=0;
  static bool previousReady=false;
  const bool enable=digitalRead(pinTxArm)==LOW;
  const bool wasArmed=armed.exchange(enable);
  if(!enable){dnNext=dnLen=0;if(wasArmed)clearBle();}
  if (mode==CLASSIC_SPP) {
    const bool overlap=sppFault.load();
    const bool connected=sppHandle.load()!=0 && spp.hasClient();
    if (reconnect.shouldRecover(millis(),connected,overlap)) {
      // Restart only the ESP32. No bond deletion, UART output or radio reset.
      // Restarting the controller from scratch clears Arduino SPP's cached handle
      // and both queues even when close notifications arrived out of order.
      armed.store(false);
      dnNext=dnLen=upNext=upLen=0;
      Serial.println(overlap?"Franks: overlapping SPP sessions; recovering Classic Bluetooth":
                             "Franks: SPP link lost; recovering Classic Bluetooth");
      Serial.flush();
      ESP.restart();
      return;
    }
    if (overlap) {
      // The library shares one RX queue across sessions. Block radio output
      // until recovery, rather than forwarding any possibly mixed bytes.
      armed.store(false);
      dnNext=dnLen=0;
      delay(1);
      return;
    }
  }
  if(mode==BLE_KISS&&bleOverflow.load()) {
    if(bleConnected.load())server->disconnect(server->getConnId());
    delay(10);return;
  }
  const uint32_t nowGen=generation.load();
  const bool ready=mode==USB_SETUP||(mode==CLASSIC_SPP?(sppHandle.load()!=0&&spp.hasClient()):
      (bleConnected.load()&&cccd->getNotifications()));
  if(!ready||nowGen!=seenGen||!previousReady){
    dnNext=dnLen=upNext=upLen=0;seenGen=nowGen;
    if(!ready){clearBle();if(mode==CLASSIC_SPP)drain(spp);}
  }
  previousReady=ready;
  // Inspect serial from the radio even before the phone has connected.
  if(upNext==upLen) {
    upNext=0;
    upLen=readBytesNow(Serial2,upstream,mode==BLE_KISS?20:sizeof(upstream));
    if(mode!=USB_SETUP) for(size_t i=0;i<upLen;i++) autoKiss.rx(upstream[i],millis());
    if(!ready) upNext=upLen;
  }
  const bool wasBusy=autoKiss.busy();
  if(mode!=USB_SETUP) {
    const int byte=autoKiss.next(millis(),enable&&!(mode==CLASSIC_SPP&&sppFault.load()),Serial2.availableForWrite()>0);
    if(byte>=0) Serial2.write(uint8_t(byte));
  }
  if(!ready){delay(1);return;}
  if(!enable) {
    if(mode==CLASSIC_SPP)drain(spp);
    if(mode==USB_SETUP)drain(Serial);
  } else if(dnNext==dnLen) {
    dnNext=0;
    if(mode==BLE_KISS) {
      portENTER_CRITICAL(&rxLock);
      dnLen=bleRx.take(down,sizeof(down));
      portEXIT_CRITICAL(&rxLock);
    } else dnLen=readBytesNow(mode==USB_SETUP?static_cast<Stream&>(Serial):static_cast<Stream&>(spp),down,sizeof(down));
  }
  // A lost session cannot cause unsent application bytes to appear in the next session.
  int room=Serial2.availableForWrite();
  if(enable&&!(mode==CLASSIC_SPP&&sppFault.load())&&!wasBusy&&!autoKiss.busy()&&nowGen==generation.load()&&room>0&&dnNext<dnLen)
    dnNext+=Serial2.write(down+dnNext,min(size_t(room),dnLen-dnNext));

  if(upNext<upLen&&nowGen==generation.load()) {
    if(mode==BLE_KISS) {
      uint32_t now=millis();
      if(now-lastNotify>=8&&bleConnected.load()&&cccd->getNotifications()){
        notifyChar->setValue(upstream+upNext,upLen-upNext);
        notifyChar->notify();lastNotify=now;upNext=upLen;
      }
    } else if(mode==CLASSIC_SPP) {
      upNext+=spp.write(upstream+upNext,upLen-upNext);
    } else {
      int free=Serial.availableForWrite();
      if(free>0)upNext+=Serial.write(upstream+upNext,min(size_t(free),upLen-upNext));
    }
  }
  delay(1);
}
