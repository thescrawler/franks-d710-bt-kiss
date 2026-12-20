/* Franks - Bluetooth Classic to RS-232 bridge for the Kenwood TM-D710GA
   Board: "ESP32 Dev Module" (original ESP32 only). Partition: Huge APP.
   Use Arduino-ESP32 core 2.0.15. Wi-Fi is never started.
   Android (Bluetooth serial) and iPhone (BLE KISS) both listen all the time. First phone to connect gets it.
   USB console, 115200 baud: type "help".                                        */
#include <BluetoothSerial.h>
#include <Preferences.h>
#include <esp_task_wdt.h>
#include <esp_gap_bt_api.h>
#include <esp_system.h>
#include <esp_sleep.h>
#include "kiss_restore.h"
#include "phone_ble.h"

// ---- pins, same names as the schematic ----
#define PIN_RADIO_TX 17
#define PIN_RADIO_RX 16
#define PIN_RADIO_RTS_SENSE 26   // low = radio is driving its RTS line (radio is on)
#define PIN_STRAP27  27          // TX enable in the older Franks Dual firmware, tied low on the board
#define PIN_KISS_JP  23          // JP5 closed (low) = auto KISS off
#define PIN_BOOT     0           // after boot: tap = check KISS now, hold 3 s = pairing
#define PIN_VSENSE   34          // input volts / 11
#define LED_LINK 13
#define LED_BT   14
#define LED_RX   18
#define LED_TX   19
#define LED_FLT  4
#define LED_BENCH 2          // blue light on most plain ESP32 boards, copies LINK
#define PIN_BOARD 25         // the Franks board pulls this high, a plain ESP32 leaves it loose
bool onBoard = false;

BluetoothSerial BT;
PhoneBle ios;
enum Who { NOBODY, ANDROID, IPHONE }; Who who = NOBODY;
Preferences cfg;
KissRestore kiss;
HardwareSerial& Radio = Serial2;

String name; uint32_t baud; bool escC, fresh;
volatile bool evOpen = false, evClose = false; volatile bool linkUp = false;
volatile uint8_t peer[6]; volatile uint32_t hLink = 0; volatile bool evGhost = false;
bool skipTail = false;                       // joined mid-frame: drop up to the next FEND
uint32_t tBT = 0, tRX = 0, tTX = 0, tDrop = 0, tStall = 0, tPairEnd = 0, nTC0 = 0;
bool dropped = false;
RTC_NOINIT_ATTR uint32_t rtcMagic, rtcKiss;  // survives a software restart

// ---- Bluetooth ----
void onSpp(esp_spp_cb_event_t e, esp_spp_cb_param_t* p) {
  if (e == ESP_SPP_SRV_OPEN_EVT) {
    if (hLink) {                             // a second call while we think the first is still up
      bool same = true; for (int i = 0; i < 6; i++) same &= peer[i] == p->srv_open.rem_bda[i];
      if (same) evGhost = true;              // same phone calling back: the old link is dead
      return;                                // anyone else is turned away by the library
    }
    hLink = p->srv_open.handle;
    for (int i = 0; i < 6; i++) peer[i] = p->srv_open.rem_bda[i];
    linkUp = true; evOpen = true;
  } else if (e == ESP_SPP_CLOSE_EVT && p->close.handle == hLink) { hLink = 0; linkUp = false; evClose = true; }
}
uint8_t known[8][6]; int nKnown = 0;         // phones paired before this moment
void loadBonds() {
  int n = 8; esp_bd_addr_t l[8];
  nKnown = 0;
  if (esp_bt_gap_get_bond_device_num() > 0 && esp_bt_gap_get_bond_device_list(&n, l) == ESP_OK)
    for (int i = 0; i < n && i < 8; i++) memcpy(known[nKnown++], l[i], 6);
}
bool isKnown() {
  uint8_t a[6]; for (int i = 0; i < 6; i++) a[i] = peer[i];
  for (int i = 0; i < nKnown; i++) if (!memcmp(known[i], a, 6)) return true;
  return false;
}
void setVisible(bool v) {
  ios.allowNew = v;
  esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, v ? ESP_BT_GENERAL_DISCOVERABLE : ESP_BT_NON_DISCOVERABLE);
}
void pairingWindow(uint32_t ms) { tPairEnd = millis() + ms; if (!tPairEnd) tPairEnd = 1; setVisible(true); Serial.println("Pairing open"); }

// ---- truck battery guard, for always-on wiring ----
uint32_t lowV;                               // millivolts, 0 = off
uint32_t inputMv() {                         // add back the 0.35 V lost in the input diode
  uint32_t a = 0; for (int i = 0; i < 16; i++) a += analogReadMilliVolts(PIN_VSENSE);
  return a / 16 * 11 + 350;
}
bool batteryLow(uint32_t margin) {           // under 9 V is USB power on the bench or engine cranking, not a flat battery
  if (!onBoard) return false;                // no battery sensor on a plain ESP32
  uint32_t v = inputMv(); return lowV && v > 9000 && v < lowV + margin;
}
void sleepMinute() {
  Serial.println("Battery low, sleeping"); Serial.flush();
  esp_sleep_enable_timer_wakeup(60ULL * 1000000ULL); esp_deep_sleep_start();
}

// ---- radio side ----
void radioSend(const char* s) {
  Radio.print(s); Radio.flush(); tTX = millis();
  Serial.printf("[kiss] sent %.*s\n", (int)strcspn(s, "\r"), s);
}

const char* resetName(esp_reset_reason_t r) {
  switch (r) { case ESP_RST_POWERON: return "power on"; case ESP_RST_BROWNOUT: return "BROWNOUT";
    case ESP_RST_SW: return "software"; case ESP_RST_PANIC: return "CRASH";
    case ESP_RST_TASK_WDT: case ESP_RST_INT_WDT: case ESP_RST_WDT: return "WATCHDOG"; default: return "other"; }
}
void logReset() {                            // keep counts in flash so a problem in the truck can be read later
  esp_reset_reason_t r = esp_reset_reason();
  char k[8]; snprintf(k, sizeof k, "r%d", (int)r);
  if (r != ESP_RST_SW) cfg.putUInt(k, cfg.getUInt(k, 0) + 1);
  Serial.printf("\nFranks starting on %s. Firmware 1.1. Last reset: %s\n", onBoard ? "a Franks board" : "a plain ESP32", resetName(r));
}
void restartClean(const char* why) {
  Serial.printf("Restarting Bluetooth: %s\n", why); Serial.flush();
  rtcMagic = 0xF4A2C5; rtcKiss = kiss.kissSeen; ESP.restart();
}

void setup() {
  setCpuFrequencyMhz(80);                    // plenty for 9600 baud, and draws less
  pinMode(PIN_BOARD, INPUT_PULLDOWN); delay(5); onBoard = digitalRead(PIN_BOARD); pinMode(PIN_BOARD, INPUT);
  pinMode(PIN_STRAP27, INPUT);               // the board pulls this low, never drive it
  pinMode(PIN_KISS_JP, INPUT_PULLUP); pinMode(PIN_BOOT, INPUT_PULLUP);
  pinMode(PIN_RADIO_RTS_SENSE, INPUT_PULLUP);
  for (int p : {LED_LINK, LED_BT, LED_RX, LED_TX, LED_FLT, LED_BENCH}) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  Serial.begin(115200);
  cfg.begin("franks", false);
  lowV = cfg.getUInt("lowv", 11800);
  if (esp_reset_reason() == ESP_RST_DEEPSLEEP && batteryLow(500)) sleepMinute();   // wait for the charger
  logReset();
  name = cfg.getString("name", "Franks 2.0");
  baud = cfg.getUInt("baud", 9600);
  escC = cfg.getBool("escc", false);
  fresh = cfg.getBool("fresh", true);
  kiss.gapMs = cfg.getUInt("gap", 100);
  kiss.idleProbeMs = cfg.getUInt("idle", 120) * 1000UL;
  kiss.restartWhenOn = cfg.getBool("onrst", true);
  kiss.enabled = cfg.getBool("kiss", true) && digitalRead(PIN_KISS_JP);
  kiss.send = radioSend;
  if (rtcMagic == 0xF4A2C5) kiss.kissSeen = rtcKiss == 1;
  rtcMagic = 0;

  Radio.setRxBufferSize(4096);
  Radio.begin(baud, SERIAL_8N1, PIN_RADIO_RX, PIN_RADIO_TX);

  if (cfg.getBool("ios", true)) ios.begin(name.c_str(), cfg.getBool("ioslock", true));
  BT.register_callback(onSpp);
  if (!BT.begin(name)) { digitalWrite(LED_FLT, HIGH); delay(2000); ESP.restart(); }
  loadBonds();
  if (nKnown == 0 && ios.bonds() == 0) pairingWindow(300000);
  else if (esp_reset_reason() == ESP_RST_POWERON) pairingWindow(120000);   // unplug and replug = add a phone
  else setVisible(false);

#if ESP_ARDUINO_VERSION_MAJOR >= 3
  esp_task_wdt_config_t w = {.timeout_ms = 10000, .idle_core_mask = 0, .trigger_panic = true};
  if (esp_task_wdt_reconfigure(&w) != ESP_OK) esp_task_wdt_init(&w);
#else
  esp_task_wdt_init(10, true);
#endif
  esp_task_wdt_add(NULL);
  kiss.request(millis(), 3000);
}

// phone -> radio
void toRadio(uint8_t b) {
  static const char pat[] = "TC 0\r"; static uint8_t m = 0;
  m = (b == (uint8_t)pat[m]) ? m + 1 : (b == 'T' ? 1 : 0);
  if (m == 5) { nTC0++; m = 0; Serial.println("[warn] 'TC 0' went to the radio, see notes on the D710 KISS bug"); }
  static bool inF = false; static uint16_t len = 0;
  if (b == 0xC0) { inF = !(inF && len); len = 0; }
  else if (inF) { if (escC && len > 0 && b == 'C') Radio.write((uint8_t)0xDB); if (++len > 1100) inF = false; }
  Radio.write(b);
}

void console() {
  static String l;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\r' && c != '\n') { if (l.length() < 80) l += c; continue; }
    if (!l.length()) continue;
    int sp = l.indexOf(' '); String k = sp < 0 ? l : l.substring(0, sp), v = sp < 0 ? "" : l.substring(sp + 1);
    l = ""; bool on = v == "on"; bool ok = true;
    if (k == "name" && v.length()) cfg.putString("name", v);
    else if (k == "baud" && (v == "9600" || v == "19200" || v == "38400" || v == "57600")) cfg.putUInt("baud", v.toInt());
    else if (k == "kiss") cfg.putBool("kiss", on);
    else if (k == "gap" && v.toInt() >= 20) cfg.putUInt("gap", v.toInt());
    else if (k == "idle" && v.length()) cfg.putUInt("idle", v.toInt());
    else if (k == "onreset") cfg.putBool("onrst", on);
    else if (k == "ios") cfg.putBool("ios", on);
    else if (k == "ioslock") cfg.putBool("ioslock", on);
    else if (k == "fresh") cfg.putBool("fresh", on);
    else if (k == "escc") cfg.putBool("escc", on);
    else if (k == "lowv" && (v == "0" || (v.toInt() >= 10500 && v.toInt() <= 12500))) cfg.putUInt("lowv", v.toInt());
    else if (k == "check") { kiss.request(millis(), 0); continue; }
    else if (k == "pair") { pairingWindow(120000); continue; }
    else if (k == "show") {
      Serial.printf("name=%s baud=%u kiss=%d gap=%u idle=%us onreset=%d fresh=%d escc=%d\n", name.c_str(), (unsigned)baud,
        kiss.enabled, (unsigned)kiss.gapMs, (unsigned)(kiss.idleProbeMs / 1000), kiss.restartWhenOn, fresh, escC);
      Serial.printf("phone=%s radioRTS=%d input=%.1fV restores=%u fault=%d tc0=%u paired=%d+%d\n", who == ANDROID ? "android" : who == IPHONE ? "iphone" : "none", !digitalRead(PIN_RADIO_RTS_SENSE),
        inputMv() / 1000.0, (unsigned)kiss.restores, kiss.fault, (unsigned)nTC0, nKnown, ios.bonds());
      for (int r = 1; r <= 10; r++) { char q[8]; snprintf(q, sizeof q, "r%d", r); uint32_t c2 = cfg.getUInt(q, 0);
        if (c2) Serial.printf("  resets, %s: %u\n", resetName((esp_reset_reason_t)r), (unsigned)c2); }
      continue;
    } else ok = false;
    if (ok) { Serial.println("Saved, restarting"); delay(100); ESP.restart(); }
    Serial.println("name X | baud 9600/19200/38400/57600 | kiss on/off | gap ms | idle seconds | onreset on/off | fresh on/off | escc on/off | ios on/off | ioslock on/off | lowv millivolts, 0=off | check | pair | show");
  }
}

void phoneUp(uint32_t now) {
  dropped = false; skipTail = kiss.radioInFrame(); tStall = 0;
  kiss.request(now, 3000);                            // give the app first go at its own init
  Serial.println(who == IPHONE ? "iPhone connected" : "Android connected");
}
void phoneGone(uint32_t now) {
  who = NOBODY; dropped = true; tDrop = now; kiss.phoneDown(); ios.clear(); ios.advertise(true);
  Serial.println("Phone gone");
}
size_t phoneWrite(const uint8_t* b, size_t n) { return who == IPHONE ? ios.write(b, n) : BT.write(b, n); }
int phoneAvailable() { return who == IPHONE ? ios.available() : who == ANDROID ? BT.available() : 0; }
int phoneRead() { return who == IPHONE ? ios.read() : BT.read(); }

void loop() {
  uint32_t now = millis();
  esp_task_wdt_reset();

  // --- link events ---
  if (evGhost) restartClean("phone called back on a dead link");
  if (evOpen) {
    evOpen = false;
    if (who == IPHONE) { BT.disconnect(); }           // already taken
    else if (!tPairEnd && nKnown && !isKnown()) {          // stranger, and pairing is closed
      uint8_t a[6]; for (int i = 0; i < 6; i++) a[i] = peer[i];
      Serial.println("Refused an unknown device"); BT.disconnect(); esp_bt_gap_remove_bond_device(a);
    } else {
      who = ANDROID; ios.advertise(false); phoneUp(now);
      if (tPairEnd) { loadBonds(); tPairEnd = 0; setVisible(false); }
    }
  }
  if (evClose) { evClose = false; if (!linkUp && who == ANDROID) phoneGone(now); }
  ios.tick(now);
  if (ios.ready() && who == NOBODY) { who = IPHONE; phoneUp(now); if (tPairEnd) { tPairEnd = 0; setVisible(false); } }
  if (ios.ready() && who == ANDROID) ios.kick();      // already taken
  if (!ios.ready() && who == IPHONE) phoneGone(now);
  // After a drop, start over with a clean Bluetooth stack. Takes about a second; the radio stays in KISS.
  if (dropped && fresh && who == NOBODY && !kiss.busy() && now - tDrop > 1000) restartClean("link dropped");
  if (tPairEnd && (int32_t)(now - tPairEnd) > 0) { tPairEnd = 0; setVisible(false); }

  // --- radio -> phone ---
  static uint8_t buf[256]; size_t n = 0;
  while (Radio.available() && n < sizeof buf) {
    uint8_t b = Radio.read(); tRX = now;
    bool pass = kiss.radioByte(b, now);
    if (skipTail) { if (b == 0xC0) skipTail = false; continue; }
    if (pass) buf[n++] = b;
  }
  if (n && who != NOBODY) {                                  // no phone: data is dropped, never replayed later
    if (phoneWrite(buf, n) == n) { tBT = now; tStall = 0; }
    else if (!tStall) tStall = now | 1;
  }
  if (tStall && now - tStall > 20000) restartClean("link stuck");

  // --- phone -> radio, held back for the moment a KISS restore takes ---
  for (int i = 0; i < 256 && !kiss.busy() && phoneAvailable() && Radio.availableForWrite() > 2; i++) {
    uint8_t b = phoneRead(); kiss.phoneByte(b, now); toRadio(b); tBT = tTX = now;
  }

  // --- radio switched on? (only works if the cable carries RTS) ---
  static int rts = -1; static uint32_t tR = 0; int r = digitalRead(PIN_RADIO_RTS_SENSE);
  if (r != rts) { if (!tR) tR = now | 1; if (now - tR > 200) { if (rts == 1 && r == 0) kiss.request(now, 4000); rts = r; tR = 0; } } else tR = 0;

  kiss.tick(now);

  // --- battery low for 10 minutes with no phone connected: sleep until it is being charged ---
  static uint32_t tV = 0, tLow = 0;
  if (now - tV > 5000) { tV = now; if (who != NOBODY || !batteryLow(0)) tLow = 0; else if (!tLow) tLow = now | 1; }
  if (tLow && now - tLow > 600000) sleepMinute();

  // --- button ---
  static uint32_t tB = 0; static bool held = false;
  if (!digitalRead(PIN_BOOT)) { if (!tB) tB = now | 1; else if (!held && now - tB > 3000) { held = true; pairingWindow(120000); } }
  else { if (tB && !held && now - tB > 40) kiss.request(now, 0); tB = 0; held = false; }

  // --- lights ---
  bool lk = who != NOBODY || (tPairEnd && (now / 150) % 2);
  digitalWrite(LED_LINK, lk); digitalWrite(LED_BENCH, lk);
  digitalWrite(LED_BT, tBT && now - tBT < 60);
  digitalWrite(LED_RX, tRX && now - tRX < 60);
  digitalWrite(LED_TX, tTX && now - tTX < 60);
  digitalWrite(LED_FLT, kiss.fault || (tStall && (now / 250) % 2));
  console();
  delay(1);
}
