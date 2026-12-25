// Joint census of the short class with every length-2 tail.
// Use lexicographic schedules, fixed physical mask order and LCS.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
using namespace std;
namespace {
constexpr int N = 20;
constexpr unsigned all = (1u << N) - 1;
bool clash[2048][2048];
unsigned graph[N], message[N], blocks[6];
int count9, count10, count3, serial;
char label[12];

void init() {
  int k = 0;
  for (unsigned i = 0; i < 64; i++)
    if (popcount(i) == 3)
      message[k++] = i;
  for (unsigned x = 0; x < 2048; x++)
    for (unsigned y = 0; y <= x; y++) {
      int d[12][12] = {};
      for (int i = 1; i <= 11; i++)
        for (int j = 1; j <= 11; j++)
          d[i][j] = (((x >> (i - 1)) ^ (y >> (j - 1))) & 1)
                        ? max(d[i - 1][j], d[i][j - 1])
                        : d[i - 1][j - 1] + 1;
      clash[x][y] = clash[y][x] = d[11][11] >= 9;
    }
}

bool tail(unsigned s) {
  unsigned a = 0, b = 0;
  while (s) {
    unsigned t = s & -s;
    a |= t;
    while (t) {
      unsigned bit = t & -t;
      unsigned adj = graph[countr_zero(t)];
      t -= bit;
      auto &same = (a & bit) ? a : b;
      auto &opposite = (a & bit) ? b : a;
      if (same & adj)
        return false;
      unsigned next = adj & s & ~opposite;
      opposite |= next;
      t |= next;
      s ^= bit;
    }
  }
  return true;
}

void short_sets(unsigned s, unsigned candidates, int k) {
  if (k == 9) {
    count9++;
    if (tail(all ^ s))
      cout << label << " " << s << " 1\n";
  }
  if (k == 10) {
    count10++;
    assert(!candidates);
    cout << label << " " << s << " " << tail(all ^ s) << "\n";
    return;
  }
  while (k + popcount(candidates) >= 9 && candidates) {
    unsigned bit = candidates & -candidates;
    candidates ^= bit;
    short_sets(s | bit, candidates & ~graph[countr_zero(bit)], k + 1);
  }
}

void score() {
  serial++;
  unsigned w[N] = {};
  bool triangle = false;
  for (int i = 0; i < N; i++) {
    graph[i] = 0;
    for (unsigned b = message[i]; b; b &= b - 1)
      w[i] |= blocks[countr_zero(b)];
    for (int j = 0; j < i; j++)
      if (clash[w[i]][w[j]]) {
        triangle |= bool(graph[i] & graph[j]);
        graph[i] |= 1u << j;
        graph[j] |= 1u << i;
      }
  }
  assert(triangle);
  count3 += triangle;
  short_sets(0, all, 0);
}

void scan(int i, int r) {
  if (i == 11)
    return score();
  for (int j = 0; j <= min(r, 5); ++j) {
    label[i] = '0' + j;
    blocks[j] ^= 1u << (10 - i);
    scan(i + 1, max(r, j + 1));
    blocks[j] ^= 1u << (10 - i);
  }
}
} // namespace
int main() {
  init();
  scan(0, 0);
  cout << serial << " " << count9 << " " << count10 << " " << count3 << "\n";
}
