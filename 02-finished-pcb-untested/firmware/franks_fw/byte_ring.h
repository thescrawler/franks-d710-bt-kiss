// Small byte queue. All or nothing on put, so a burst that does not fit is never half stored.
#pragma once
#include <stdint.h>
#include <stddef.h>
template <size_t N> class Ring {
  uint8_t d[N]; size_t r = 0, c = 0;
 public:
  size_t size() const { return c; }
  void clear() { r = c = 0; }
  bool put(const uint8_t* b, size_t n) { if (n > N - c) return false; for (size_t i = 0; i < n; i++) d[(r + c + i) % N] = b[i]; c += n; return true; }
  size_t take(uint8_t* o, size_t m) { size_t n = m < c ? m : c; for (size_t i = 0; i < n; i++) { o[i] = d[r]; r = (r + 1) % N; } c -= n; return n; }
};
