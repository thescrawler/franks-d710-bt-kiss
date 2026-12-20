#include "../franks_fw/byte_ring.h"
#include <deque>
#include <cstdio>
#include <cstdlib>
int main(){Ring<64>q;std::deque<uint8_t>m;for(int i=0;i<200000;i++){uint8_t b[80];size_t n=rand()%30;if(rand()&1){for(size_t k=0;k<n;k++)b[k]=rand();bool ok=q.put(b,n);if(ok!=(n<=64-m.size()))return 1;if(ok)m.insert(m.end(),b,b+n);}else{size_t g=q.take(b,n);if(g!=(n<m.size()?n:m.size()))return 2;for(size_t k=0;k<g;k++){if(b[k]!=m.front())return 3;m.pop_front();}}if(q.size()!=m.size())return 4;}puts("queue test PASS");}
