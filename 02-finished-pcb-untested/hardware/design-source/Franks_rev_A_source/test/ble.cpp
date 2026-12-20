#include "BLEDevice.h"
#include "BLE2902.h"
#include "BLESecurity.h"
#include <vector>
#include <array>
#include <cstdlib>
using namespace std; typedef array<uint8_t,6> A;
uint32_t T=0; vector<A> bonds; bool note=0; int adv=0,disc=0; string sent,wr;
BLEServerCallbacks*sc; BLECharacteristicCallbacks*cc; BLESecurityCallbacks*pc; BLEServer S; BLEService V; BLECharacteristic C; BLEAdvertising AD; HardwareSerial Serial,Serial2; bool pend=0;
uint32_t millis(){return T;} void portENTER_CRITICAL(portMUX_TYPE*){} void portEXIT_CRITICAL(portMUX_TYPE*){}
void HardwareSerial::println(const char*){}
int esp_ble_get_bond_device_num(){return bonds.size();}
int esp_ble_get_bond_device_list(int*n,esp_ble_bond_dev_t*d){*n=bonds.size();for(size_t i=0;i<bonds.size();i++)memcpy(d[i].bd_addr,bonds[i].data(),6);return 0;}
int esp_ble_remove_bond_device(uint8_t*a){for(size_t i=0;i<bonds.size();i++)if(!memcmp(bonds[i].data(),a,6)){bonds.erase(bonds.begin()+i);break;}return 0;}
bool BLE2902::getNotifications(){return note;} void BLE2902::setNotifications(bool b){note=b;}
void BLEDescriptor::setAccessPermissions(int){} void BLECharacteristic::addDescriptor(BLEDescriptor*){} void BLECharacteristic::setCallbacks(BLECharacteristicCallbacks*c){cc=c;}
void BLECharacteristic::setAccessPermissions(int){} void BLECharacteristic::setValue(uint8_t*b,size_t n){sent.append((char*)b,n);} void BLECharacteristic::notify(){} string BLECharacteristic::getValue(){return wr;}
BLECharacteristic*BLEService::createCharacteristic(const char*,uint32_t){return &C;} void BLEService::start(){}
void BLEServer::setCallbacks(BLEServerCallbacks*c){sc=c;} BLEService*BLEServer::createService(const char*){return &V;} void BLEServer::disconnect(uint16_t){disc++;pend=1;} uint16_t BLEServer::getConnId(){return 0;} void BLEServer::updateConnParams(bda_t,uint16_t,uint16_t,uint16_t,uint16_t){}
void BLEAdvertising::addServiceUUID(const char*){} void BLEAdvertising::setScanResponse(bool){}
void BLEDevice::init(string){} BLEServer*BLEDevice::createServer(){return &S;} void BLEDevice::setEncryptionLevel(int){} void BLEDevice::setSecurityCallbacks(BLESecurityCallbacks*c){pc=c;} BLEAdvertising*BLEDevice::getAdvertising(){return &AD;} void BLEDevice::startAdvertising(){adv++;} void BLEDevice::stopAdvertising(){}
void BLESecurity::setAuthenticationMode(int){} void BLESecurity::setCapability(int){} void BLESecurity::setInitEncryptionKey(int){} void BLESecurity::setRespEncryptionKey(int){}
#include PB
int bad=0;void ck(const char*n,bool o){printf("%s %s\n",o?"ok  ":"FAIL",n);bad+=!o;}
PhoneBle*P;
void run(int ms){for(int i=0;i<ms;i++){T++;P->tick(T);if(pend){pend=0;sc->onDisconnect(&S);}}}
void boot(){T=100000;disc=0;pend=0;note=0;P=new PhoneBle;P->begin("x",true);}
void con(){esp_ble_gatts_cb_param_t p{};sc->onConnect(&S,&p);}
void auth(bool ok){esp_ble_auth_cmpl_t r{};r.success=ok;pc->onAuthenticationComplete(r);}
int main(){A a{1},b{2};
 bonds={};boot();P->allowNew=1;con();run(50);bonds.push_back(a);auth(1);note=1;run(50);ck("new phone, window open: paired",P->ready()&&bonds.size()==1);
 bonds={};boot();P->allowNew=1;con();run(50);note=1;run(5);P->allowNew=0;run(20);bonds.push_back(a);auth(1);run(50);ck("window closes while pairing finishes: kept",P->ready()&&bonds.size()==1&&!disc);
 sc->onDisconnect(&S);run(200000);con();run(30);auth(1);note=1;run(100000);ck("same phone back later, window shut: stays",P->ready()&&!disc);
 boot();con();run(200);note=1;run(100000);ck("returning phone, no pairing event: stays past 45 s",P->ready()&&!disc);
 wr="hi";cc->onWrite(&C);ck("returning phone can send",P->available()==2&&P->read()=='h');
 boot();con();run(30);bonds.push_back(b);auth(1);note=1;run(20);ck("stranger, window shut: hung up and forgotten",disc&&!P->ready()&&bonds.size()==1&&bonds[0]==a);
 boot();con();run(30);auth(1);note=1;run(1000);ck("paired phone pairs again, window shut: allowed",P->ready()&&!disc);
 boot();con();run(44000);ck("silent phone: waits",!disc);run(2000);ck("silent phone: hung up at 45 s",disc==1);
 boot();con();run(10);auth(0);run(4000);ck("failed pairing: short wait",!disc);run(2000);ck("failed pairing: hung up",disc);
 printf("%d failures\n",bad);return bad;}
