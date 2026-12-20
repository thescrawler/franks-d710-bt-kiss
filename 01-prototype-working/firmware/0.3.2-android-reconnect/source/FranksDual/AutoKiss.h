#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>

// Listen for the observed TM-D710GA English startup signature and command prompt.
// No initial probe. No config writes after verifying the radio entered KISS.
// Sync is passive again after success/failure, so a radio-only restart is handled.
class AutoKiss {
 public:
  enum class State { Listen, Prompt, Set, SetReply, Query, QueryReply, Restart, Settle };
  State state() const { return phase; }
  bool busy() const { return phase != State::Listen; }

  void rx(uint8_t b, uint32_t now) {
    const bool idle = elapsed(now,lastRx,350);
    lastRx=now;
    if (b==0xc0) {
      // In command mode this byte is also grounds to abandon an ambiguous exchange.
      clear();
      banner=0;
      if (phase!=State::Settle) phase=State::Listen;
      inFrame=!inFrame;
      return;
    }
    // A power cycle can interrupt a binary frame without a closing delimiter.
    if (idle) { inFrame=false; clear(); }
    if (inFrame || phase==State::Settle) return;
    if (b=='\r'||b=='\n'||b==7) {
      if (!bad&&len) onLine(now);
      clear();
      return;
    }
    if (b<32||b>126||len==sizeof(line)-1) { bad=true; return; }
    if (!bad) { line[len++]=char(b); line[len]=0; }
  }

  // A nonnegative return is one byte, to be written only when UART has space.
  // loop() supplies the physical TX arm on every pass.
  int next(uint32_t now,bool armed,bool room) {
    if (phase==State::Settle) {
      if (elapsed(now,since,1200)) abort();
      return -1;
    }
    if (phase==State::Listen) return -1;
    uint32_t limit=phase==State::Prompt?8000:2500;
    if (elapsed(now,since,limit)) { abort(); return -1; }
    if (!armed) {
      if (phase!=State::Prompt) abort();
      return -1;
    }
    if (elapsed(now,lastRx,100) && exact("cmd:")) {
      if (phase==State::Prompt) start(State::Set,now);
      else if (phase==State::SetReply) start(State::Query,now);
      else if (phase==State::QueryReply && on) start(State::Restart,now);
    }
    if (!room || !elapsed(now,lastTx,20)) return -1;
    const char* command = phase==State::Set?"KISS ON\r":
                          phase==State::Query?"KISS\r":
                          phase==State::Restart?"RESTART\r":nullptr;
    if (!command) return -1;
    const uint8_t b=command[pos++];
    lastTx=now;
    if (!command[pos]) {
      State nextPhase=phase==State::Set?State::SetReply:
                      phase==State::Query?State::QueryReply:State::Settle;
      start(nextPhase,now);
    }
    return b;
  }

 private:
  State phase=State::Listen;
  uint32_t since=0,lastRx=0,lastTx=0,bannerAt=0;
  unsigned banner=0;
  char line[96]={};
  size_t len=0,pos=0;
  bool bad=false,on=false,inFrame=false;

  static bool elapsed(uint32_t now,uint32_t then,uint32_t interval) { return now-then>=interval; }
  void clear() { len=0; line[0]=0; bad=false; }
  bool exact(const char* s) const { return !bad && strcmp(line,s)==0; }
  void abort() { phase=State::Listen; banner=0; on=false; clear(); }
  void start(State s,uint32_t now) { phase=s; since=now; pos=0; clear(); if (s==State::QueryReply) on=false; }
  void onLine(uint32_t now) {
    if (exact("Kenwood Radio Modem")) {
      banner=1;
      bannerAt=now;
      return;
    }
    if (banner==1 && !elapsed(now,bannerAt,2000) && exact("AX.25 Level 2 Version 2.0")) {
      start(State::Prompt,now);
      banner=0;
      return;
    }
    banner=0;
    if (phase==State::QueryReply && !strncmp(line,"KISS",4)) {
      const char* p=line+4;
      while (*p==' ') ++p;
      on = p>line+4 && strncmp(p,"ON",2)==0;
      if (on) { p+=2; while (*p==' ') ++p; on=!*p; }
    }
  }
};
