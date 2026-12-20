// Count subsets surviving the necessary pair constraints. Add vertices in
// order. Only the component of the newly added vertex needs checking.
#include <algorithm>
#include <cassert>
#include <iostream>
using Mask = unsigned;
using namespace std;
Mask edge[24], part[3];
int best, ties, example, common, possible;
int hist[25];

void visit(Mask kept, Mask free) {
  int size = __builtin_popcount(kept);
  ++hist[size];
  if (size > best) {
    best = size;
    ties = 0;
    example = common = kept;
    possible = 0;
  }
  if (size == best) {
    ++ties;
    common &= kept;
    possible |= kept;
  }
  while (free) {
    Mask one = free & -free;
    free ^= one;
    Mask connected = one, front = one;
    while (front) {
      int i = __builtin_ctz(front);
      front &= front - 1;
      auto more = edge[i] & kept & ~connected;
      connected |= more;
      front |= more;
    }
    bool ok = true;
    for (auto g : part)
      if (__builtin_popcount(connected & g) > 1)
        ok = false;
    if (ok)
      visit(kept | one, free);
  }
}
int main() {
  int n;
  while (cin >> n) {
    assert(n > 0 && n <= 24);
    for (auto &g : part)
      cin >> g;
    for (int i = 0; i < n; ++i)
      cin >> edge[i];
    fill(hist, hist + 25, 0);
    best = -1;
    visit(0, (1u << n) - 1);
    cout << n << " " << best << " " << ties << " " << example << " " << common
         << " " << possible;
    for (int i = 0; i <= best; i++)
      cout << " " << hist[i];
    cout << "\n";
  }
}
