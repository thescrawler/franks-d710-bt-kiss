// KISS auto-restore logic for Franks. No Arduino calls, so it can be tested on a PC.
#pragma once
#include <stdint.h>
#include <string.h>
#include <ctype.h>

class KissRestore {
 public:
  enum State { IDLE, SETTLE, WAIT_REPLY, WAIT_PROMPT, VERIFY };
  // settings
  bool enabled = true;
  bool restartWhenOn = true;    // reply "ON" arrived as text, so KISS is set but not running yet
  uint32_t gapMs = 100;         // minimum gap between sends (radio needs >= 20)
  uint32_t replyMs = 1500;      // how long to wait for a reply
  uint32_t idleProbeMs = 120000;// re-check a silent radio this often, 0 = never
  uint32_t phoneTextHoldMs = 5000; // stay out of the way while the app types commands
  void (*send)(const char*) = nullptr;
  // status
  bool fault = false;
  bool kissSeen = false;        // last known radio mode was KISS
  uint32_t restores = 0;

  bool busy() const { return st == WAIT_REPLY || st == WAIT_PROMPT; }
  bool radioInFrame() const { return rFrame; }
  State state() const { return st; }

  // ask for a check: board boot, radio power edge, phone connected, button
  void request(uint32_t now, uint32_t settle) { tries = 0; fault = false; arm(now, settle); }

  // Returns true if this byte should go to the phone.
  bool radioByte(uint8_t b, uint32_t now) {
    lastRadio = now;
    if (b == 0xC0) {                      // FEND
      if (rFrame && rLen > 1) { kissSeen = true; tries = 0; fault = false; rFrame = false; rLen = 0; clr(); return true; }
      rFrame = true; rLen = 0; clr(); return true;
    }
    if (rFrame) {
      if (rLen == 0 && (b & 0x0F) != 0) { rFrame = false; }   // radio only ever sends data frames
      else { if (++rLen > 1100) { rFrame = false; rLen = 0; } return true; }
    }
    push(b);
    if (ends("CMD:")) onPrompt(now);
    return !busy();
  }

  void phoneByte(uint8_t b, uint32_t now) {
    lastPhone = now;
    if (b == 0xC0) { if (pFrame && pLen > 0) { pFrame = false; terminal = false; } else pFrame = true; pLen = 0; return; }
    if (pFrame) { if (++pLen > 1100) pFrame = false; return; }
    lastPhoneText = now; phoneText = true; terminal = true;
    if (b == '\r') {                      // an app init ends in RESTART, after that nobody is typing
      if (pn == 7 && !memcmp(pt, "RESTART", 7)) terminal = false;
      pn = 0;
    } else if (b != '\n') { if (pn < 8) pt[pn++] = toupper(b); }
  }
  void phoneDown() { pFrame = false; pLen = 0; pn = 0; phoneText = false; }

  void tick(uint32_t now) {
    if (!enabled) { st = IDLE; return; }
    switch (st) {
      case IDLE:
        if (idleProbeMs && kissSeen && !terminal && now - lastRadio > idleProbeMs && now - lastProbe > idleProbeMs) arm(now, 0);
        break;
      case SETTLE:
        if ((int32_t)(now - due) < 0) break;
        if (phoneText && now - lastPhoneText < phoneTextHoldMs) break;   // app is doing its own init
        // Someone has been typing commands. The TNC could be in converse mode, where anything
        // we send would go out over the air, so wait for a cmd: prompt that proves otherwise.
        if (terminal) { st = IDLE; break; }
        if (pFrame && now - lastPhone < 2000) break;                     // never cut into a phone frame
        pFrame = false;
        clr(); lastProbe = now; tx("KISS\r", now); st = WAIT_REPLY;
        break;
      case WAIT_REPLY:
        if (now - sent < gapMs) break;
        if (prompt || now - sent > replyMs) {
          int r = reply();
          if (r == 0) { tx("KISS ON\r", now); clr(); st = WAIT_PROMPT; }
          else if (r == 1 && restartWhenOn) { tx("RESTART\r", now); finish(now); }
          else st = IDLE;      // silence = already in KISS, or radio off. Unclear = leave it alone.
        }
        break;
      case WAIT_PROMPT:        // RESTART only after the radio took KISS ON
        if (now - sent < gapMs) break;
        if (prompt || now - sent > replyMs) { tx("RESTART\r", now); finish(now); }
        break;
      case VERIFY:
        if ((int32_t)(now - due) < 0) break;
        st = IDLE;
        if (!prompt) tries = 0;                       // radio went quiet: it took
        else if (tries >= 3) fault = true;            // still answering in text: give up, light the LED
        else arm(now, 500);
        break;
    }
  }

 private:
  State st = IDLE;
  char t[65] = {0}; uint8_t n = 0;
  bool rFrame = false, pFrame = false, phoneText = false, prompt = false, terminal = false;
  char pt[8] = {0}; uint8_t pn = 0;
  uint16_t rLen = 0, pLen = 0;
  uint8_t tries = 0;
  uint32_t due = 0, sent = 0, lastRadio = 0, lastPhone = 0, lastPhoneText = 0, lastProbe = 0;

  void arm(uint32_t now, uint32_t settle) { if (!busy()) { due = now + settle; st = SETTLE; } }
  void tx(const char* s, uint32_t now) { if (send) send(s); sent = now; prompt = false; }
  void finish(uint32_t now) { kissSeen = true; restores++; tries++; due = now + 3000; st = VERIFY; clr(); }
  void clr() { n = 0; t[0] = 0; }
  void push(uint8_t b) {
    if (n == 64) { memmove(t, t + 32, 32); n = 32; }
    t[n++] = (b >= 32 && b < 127) ? toupper(b) : ' '; t[n] = 0;
  }
  bool ends(const char* s) { size_t l = strlen(s); return n >= l && !memcmp(t + n - l, s, l); }
  // 0 = OFF, 1 = ON, -1 = none/unclear. Whole words only.
  int reply() {
    char c[65]; strcpy(c, t); int r = -1;
    for (char* w = strtok(c, " :."); w; w = strtok(nullptr, " :.")) {
      if (!strcmp(w, "OFF")) r = 0; else if (!strcmp(w, "ON")) r = 1;
    }
    return r;
  }
  void onPrompt(uint32_t now) {
    if (!phoneText || now - lastPhoneText >= phoneTextHoldMs) terminal = false;
    if (busy() || st == VERIFY) { prompt = true; return; }
    if (!enabled || st == SETTLE || fault) return;
    // A "cmd:" prompt outside a frame means the radio has fallen out of KISS.
    arm(now, 500);
  }
};
