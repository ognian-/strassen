// An extension must hit each of the specified nonzero linear tests.
// The price is movement. All extra observations may be retained.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <utility>
using W = unsigned;
using Half = unsigned long long;
using Bits = unsigned __int128;
static W overlap[15], pos[16], slot[8];
static int cap, height, path[24], winner[24], calls;
static long long effort;
static Bits answers[65536], needed;
static int parity[65536];

static inline bool down(int i) { return pos[i] > pos[i + 1]; }
static bool dfs(int depth, int width, W sleeping, Bits miss, int debt) {
  ++effort;
  if (!miss && !debt) {
    calls = depth;
    for (int i = 0; i < depth; ++i)
      winner[i] = path[i];
    return true;
  }
  if (!width || debt > width)
    return false;
  W choices = 32767u & ~sleeping;
  while (choices) {
    int i = __builtin_ctz(choices);
    choices &= choices - 1;
    int sign = down(i) ? -1 : 1;
    if (height + sign > cap)
      continue;
    W s = slot[i % 8] ^ pos[i] ^ pos[i + 1];
    Bits rest = miss & ~answers[s];
    int left = std::max(0, debt - parity[s]);
    if (width == 1 && (rest || left))
      continue;
    path[depth] = i;
    W old = std::exchange(slot[i % 8], s);
    std::swap(pos[i], pos[i + 1]);
    height += sign;
    W keep = sleeping & ~overlap[i];
    if (height == cap)
      for (W r = keep; r; r &= r - 1) {
        int j = __builtin_ctz(r);
        if (!down(j))
          keep ^= 1u << j;
      }
    bool ok = dfs(depth + 1, width - 1, keep, rest, left);
    height -= sign;
    std::swap(pos[i], pos[i + 1]);
    slot[i % 8] = old;
    if (ok)
      return true;
    sleeping |= 1u << i;
  }
  return false;
}

int main() {
  int k, N;
  assert(std::scanf("%d%d%d", &cap, &k, &N) == 3 && k < 128 && N == 12870);
  needed = (Bits(1) << k) - 1;
  for (int t = 0; t < N; ++t) {
    W s;
    Half a, b;
    int p;
    assert(std::scanf("%u%llu%llu%d", &s, &a, &b, &p) == 4 && s < 65536);
    answers[s] = (Bits(b) << 64) | a;
    parity[s] = p;
  }
  for (int i = 0; i < 15; ++i) {
    for (int j = 0; j < 15; ++j)
      if (i == j || i + 1 == j || i == j + 1 || i % 8 == j % 8)
        overlap[i] |= 1u << j;
  }
  int start, top, debt;
  while (std::scanf("%d%d%d", &start, &top, &debt) == 3) {
    assert(top < 24);
    height = 0;
    for (int i = 0; i < 16; ++i) {
      int a;
      assert(std::scanf("%d", &a) == 1 && a >= 0 && a < 16);
      pos[i] = 1u << a;
      for (int j = 0; j < i; ++j)
        height += pos[j] > pos[i];
    }
    assert(height <= cap);
    for (int i = 0; i < 8; ++i) {
      slot[i] = 0;
      for (int j = i + 1; j <= i + 8; ++j)
        slot[i] |= pos[j];
    }
    for (int h = start; h <= top; ++h) {
      calls = -1;
      effort = 0;
      bool ok = dfs(0, h, 0, needed, debt);
      std::printf("%d %d %lld %d", debt, h, effort, calls);
      if (ok)
        for (int j = 0; j < calls; ++j)
          std::printf(" %d", winner[j]);
      std::puts("");
      std::fflush(stdout);
      if (ok)
        break;
    }
  }
}
