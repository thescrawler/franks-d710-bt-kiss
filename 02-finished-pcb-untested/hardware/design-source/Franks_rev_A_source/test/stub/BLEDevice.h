#pragma once
#include "Arduino.h"
typedef uint8_t bda_t[6];
union esp_ble_gatts_cb_param_t{struct{bda_t remote_bda;}connect;};
struct esp_ble_auth_cmpl_t{bool success;};
enum{ESP_BLE_SEC_ENCRYPT,ESP_LE_AUTH_REQ_SC_BOND,ESP_IO_CAP_NONE,ESP_BLE_ENC_KEY_MASK=1,ESP_BLE_ID_KEY_MASK=2,ESP_GATT_PERM_WRITE_ENCRYPTED=4,ESP_GATT_PERM_READ_ENCRYPTED=8};
struct esp_ble_bond_dev_t{bda_t bd_addr;int bond_key[20];};
int esp_ble_get_bond_device_num();int esp_ble_get_bond_device_list(int*,esp_ble_bond_dev_t*);int esp_ble_remove_bond_device(uint8_t*);
struct BLEServer;struct BLECharacteristic;
struct BLEServerCallbacks{virtual void onConnect(BLEServer*){}virtual void onConnect(BLEServer*,esp_ble_gatts_cb_param_t*){}virtual void onDisconnect(BLEServer*){}};
struct BLECharacteristicCallbacks{virtual void onWrite(BLECharacteristic*){}};
struct BLESecurityCallbacks{virtual uint32_t onPassKeyRequest()=0;virtual void onPassKeyNotify(uint32_t)=0;virtual bool onSecurityRequest()=0;virtual void onAuthenticationComplete(esp_ble_auth_cmpl_t)=0;virtual bool onConfirmPIN(uint32_t)=0;};
struct BLEDescriptor{void setAccessPermissions(int);};
struct BLECharacteristic{enum{PROPERTY_WRITE=1,PROPERTY_WRITE_NR=2,PROPERTY_NOTIFY=4};void addDescriptor(BLEDescriptor*);void setCallbacks(BLECharacteristicCallbacks*);void setAccessPermissions(int);void setValue(uint8_t*,size_t);void notify();std::string getValue();};
struct BLEService{BLECharacteristic*createCharacteristic(const char*,uint32_t);void start();};
struct BLEServer{void setCallbacks(BLEServerCallbacks*);BLEService*createService(const char*);void disconnect(uint16_t);uint16_t getConnId();void updateConnParams(bda_t,uint16_t,uint16_t,uint16_t,uint16_t);};
struct BLEAdvertising{void addServiceUUID(const char*);void setScanResponse(bool);};
struct BLEDevice{static void init(std::string);static BLEServer*createServer();static void setEncryptionLevel(int);static void setSecurityCallbacks(BLESecurityCallbacks*);static BLEAdvertising*getAdvertising();static void startAdvertising();static void stopAdvertising();};
