#pragma once
#include <stddef.h>
#include <stdint.h>
#include <string.h>
// The caller owns serialization; this class is independently host-testable.
template <size_t Capacity> class ByteRing {
  uint8_t data_[Capacity];
  size_t read_=0, write_=0, count_=0;
public:
  size_t size() const { return count_; }
  void clear() { read_=write_=count_=0; }
  bool put(const uint8_t* bytes,size_t n) {
    if(n>Capacity-count_)return false;
    for(size_t i=0;i<n;i++){ data_[write_]=bytes[i];write_=(write_+1)%Capacity; }
    count_+=n;return true;
  }
  size_t take(uint8_t* out,size_t max) {
    size_t n=max<count_?max:count_;
    for(size_t i=0;i<n;i++){out[i]=data_[read_];read_=(read_+1)%Capacity;}
    count_-=n;return n;
  }
};
