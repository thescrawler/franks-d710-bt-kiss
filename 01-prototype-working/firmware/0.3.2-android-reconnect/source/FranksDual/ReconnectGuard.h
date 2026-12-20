#pragma once
#include <stdint.h>

// Count a close only after Classic SPP has actually been usable on this boot.
// Sleep/polling while disconnected before the first connection never reboots.
class ReconnectGuard {
 public:
  bool shouldRecover(uint32_t now,bool connected,bool overlap) {
    if (overlap) {
      if (!overlapPending) { overlapPending=true; overlapAt=now; }
      return now-overlapAt>=350;
    }
    if (connected) { hadClient=true; down=false; return false; }
    if (!hadClient) return false;
    if (!down) { down=true; downAt=now; }
    return now-downAt>=2500;
  }
 private:
  bool hadClient=false,down=false,overlapPending=false;
  uint32_t overlapAt=0,downAt=0;
};
