// iPhone side: the published BLE KISS service (github.com/hessu/aprs-specs), used by aprs.fi, RadioMail and others.
// Library calls follow the Franks Dual 0.2, which was built with core 2.0.15.
#pragma once
#include <Arduino.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>
#include <BLESecurity.h>
#include "byte_ring.h"

class PhoneBle : BLEServerCallbacks, BLECharacteristicCallbacks, BLESecurityCallbacks {
 public:
  volatile bool allowNew = false;            // pairing window
  void begin(const char* name, bool lock) {
    on = true; locked = lock;
    BLEDevice::init(name);
    if (lock) {                              // iPhone shows one "Pair" prompt, then remembers
      BLEDevice::setEncryptionLevel(ESP_BLE_SEC_ENCRYPT);
      BLEDevice::setSecurityCallbacks(this);
      BLESecurity* s = new BLESecurity();
      s->setAuthenticationMode(ESP_LE_AUTH_REQ_SC_BOND);
      s->setCapability(ESP_IO_CAP_NONE);
      s->setInitEncryptionKey(ESP_BLE_ENC_KEY_MASK | ESP_BLE_ID_KEY_MASK);
      s->setRespEncryptionKey(ESP_BLE_ENC_KEY_MASK | ESP_BLE_ID_KEY_MASK);
    }
    snap();
    srv = BLEDevice::createServer(); srv->setCallbacks(this);
    BLEService* sv = srv->createService("00000001-ba2a-46c9-ae49-01b0961f68bb");
    BLECharacteristic* in = sv->createCharacteristic("00000002-ba2a-46c9-ae49-01b0961f68bb",
        BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
    out = sv->createCharacteristic("00000003-ba2a-46c9-ae49-01b0961f68bb", BLECharacteristic::PROPERTY_NOTIFY);
    cccd = new BLE2902(); out->addDescriptor(cccd); in->setCallbacks(this);
    if (lock) {
      in->setAccessPermissions(ESP_GATT_PERM_WRITE_ENCRYPTED);
      cccd->setAccessPermissions(ESP_GATT_PERM_READ_ENCRYPTED | ESP_GATT_PERM_WRITE_ENCRYPTED);
    }
    sv->start();
    BLEAdvertising* a = BLEDevice::getAdvertising();
    a->addServiceUUID("00000001-ba2a-46c9-ae49-01b0961f68bb"); a->setScanResponse(true);
    advertise(true);
  }
  int bonds() { return on ? esp_ble_get_bond_device_num() : 0; }
  // When locked, the app can only turn notifications on over an encrypted link, so that alone proves the
  // phone is paired. Don't wait for a "pairing complete" event: a returning phone may not cause one.
  bool ready() { return on && conn && !vet && cccd->getNotifications(); }
  void advertise(bool v) {
    if (!on) return;
    want = v; if (v && !conn) BLEDevice::startAdvertising(); else if (!v) BLEDevice::stopAdvertising();
  }
  void kick() { if (conn) srv->disconnect(srv->getConnId()); }
  void clear() { lock_(); rx.clear(); tx.clear(); unlock_(); lost = false; }
  int available() { lock_(); int n = rx.size(); unlock_(); return n; }
  int read() { uint8_t b; lock_(); size_t n = rx.take(&b, 1); unlock_(); return n ? b : -1; }
  size_t write(const uint8_t* b, size_t n) { return tx.put(b, n) ? n : 0; }
  void tick(uint32_t now) {
    if (!on) return;
    if (conn && allowNew) okNew = true;                                     // paired while the window was open
    if (vet) { if (okNew || !dropStrangers()) { snap(); vet = false; } else { Serial.println("Refused a new iPhone, pairing is closed"); kick(); } }
    if (conn && !ready() && now - tConn > 45000) { kick(); tConn = now; }   // connected but never asked for data
    if (lost) kick();                                                       // app outran the radio: clean break, not a torn packet
    if (ready() && tx.size() && now - tNote >= 8) {
      uint8_t b[20]; size_t n = tx.take(b, 20); out->setValue(b, n); out->notify(); tNote = now;
    }
  }

 private:
  bool on = false, locked = true, want = true;
  volatile bool conn = false, vet = false, okNew = false, lost = false; volatile uint32_t tConn = 0; uint32_t tNote = 0;
  BLEServer* srv = nullptr; BLECharacteristic* out = nullptr; BLE2902* cccd = nullptr;
  esp_ble_bond_dev_t dev[16]; uint8_t had[16][6]; int nHad = 0;             // phones already paired
  Ring<2048> rx; Ring<4096> tx;
  portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
  void lock_() { portENTER_CRITICAL(&mux); } void unlock_() { portEXIT_CRITICAL(&mux); }

  void snap() {
    int n = 16; nHad = 0;
    if (esp_ble_get_bond_device_num() > 0 && esp_ble_get_bond_device_list(&n, dev) == ESP_OK)
      for (int i = 0; i < n && i < 16; i++) memcpy(had[nHad++], dev[i].bd_addr, 6);
  }
  bool dropStrangers() {                                                    // forget any phone that was not paired before
    int n = 16; bool any = false;
    if (esp_ble_get_bond_device_num() <= 0 || esp_ble_get_bond_device_list(&n, dev) != ESP_OK) return false;
    for (int i = 0; i < n && i < 16; i++) {
      bool old = false; for (int j = 0; j < nHad; j++) old |= !memcmp(had[j], dev[i].bd_addr, 6);
      if (!old) { esp_ble_remove_bond_device(dev[i].bd_addr); any = true; }
    }
    return any;
  }

  void onConnect(BLEServer* s, esp_ble_gatts_cb_param_t* p) override {
    vet = false; okNew = allowNew; lost = false; cccd->setNotifications(false); lock_(); rx.clear(); unlock_();
    tConn = millis(); conn = true;
    s->updateConnParams(p->connect.remote_bda, 0x0c, 0x18, 0, 400);         // notice a lost phone in about 4 s
  }
  void onDisconnect(BLEServer*) override { conn = false; vet = false; cccd->setNotifications(false); if (want) BLEDevice::startAdvertising(); }
  void onWrite(BLECharacteristic* c) override {
    auto v = c->getValue(); if (!v.length() || !ready()) return;
    lock_(); bool ok = rx.put((const uint8_t*)v.data(), v.length()); unlock_(); if (!ok) lost = true;
  }
  // Pairing needs no codes. The pairing window is enforced afterwards in tick(), by checking the paired list,
  // so a phone that is already on the list is never turned away.
  uint32_t onPassKeyRequest() override { return 0; }
  void onPassKeyNotify(uint32_t) override {}
  bool onConfirmPIN(uint32_t) override { return true; }
  bool onSecurityRequest() override { return true; }
  void onAuthenticationComplete(esp_ble_auth_cmpl_t r) override {
    if (r.success) vet = true; else tConn = millis() - 40000;               // failed: 5 s to sort itself out, then hang up
  }
};
