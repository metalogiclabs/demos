#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <limits>
#include "copilot_types.h"
#include "copilot.h"
#include "copilot.c"
static_assert(sizeof(double)==8 && std::numeric_limits<double>::is_iec559);
double input_signal;
static unsigned count;
void handlerKeepRoverInCheck() { ++count; }
int main() {
  uint64_t word;
  while (std::fread(&word, sizeof word, 1, stdin)==1) {
    std::memcpy(&input_signal, &word, sizeof word);
    count=0;
    step();
    if(count>1) return 2;
    std::putchar(count);
  }
  return std::ferror(stdin) || std::ferror(stdout);
}
