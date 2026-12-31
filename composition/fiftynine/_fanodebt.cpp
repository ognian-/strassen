// An unrestricted multiset minus q copies of every edge, h=9q+r.
// The degree and edge bounds here follow by averaging over specified stars.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>

using namespace std;
using Row = array<int, 21>;
unsigned masks[105];
int r, s, degree[7], leftover[7], I[21], J[21];
long long stages, count, okay, wins;
Row lowerbound, upperbound, current, base, later;

int up(int x, int b) { return x / b + int(x % b > 0); }
int down(int x, int b) { return -up(-x, b); }

void moves(int k) {
  if (k == 21) {
    if (leftover[6])
      return;
    ++::count;
    int peak = 0;
    for (unsigned m : masks) {
      int a = 0;
      for (; m; m &= m - 1)
        a += current[countr_zero(m)];
      if (a < r)
        return;
      peak = max(peak, a);
    }
    if (!okay++)
      later = current;
    if (peak <= s - r && !wins++)
      base = current;
    return;
  }
  int i = I[k], j = J[k];
  int first = (j == 6 ? leftover[i] : 0);
  int top = min({leftover[i], leftover[j], upperbound[k] - lowerbound[k]});
  for (int z = first; z <= top; ++z) {
    leftover[i] -= z;
    leftover[j] -= z;
    current[k] = lowerbound[k] + z;
    moves(k + 1);
    leftover[i] += z;
    leftover[j] += z;
  }
}

void rows(int k, int amount, int lo) {
  if (k == 7) {
    if (amount)
      return;
    ++stages;
    copy(degree, degree + 7, leftover);
    for (int p = 0; p < 21; ++p) {
      int i = I[p], j = J[p], z = degree[i] + degree[j];
      lowerbound[p] = up(5 * r + 2 * z - 3 * s, 6);
      upperbound[p] = down(5 * s - z - 10 * r, 3);
      // A conclusion of averaging for just the levels searched.
      assert(lowerbound[p] >= 0);
      if (upperbound[p] < lowerbound[p])
        return;
      leftover[i] -= lowerbound[p];
      leftover[j] -= lowerbound[p];
      if (min(leftover[i], leftover[j]) < 0)
        return;
    }
    moves(0);
    return;
  }
  for (int w = lo; w * (7 - k) <= amount; ++w) {
    degree[k] = w;
    rows(k + 1, amount - w, w);
  }
}

int main() {
  int k = 0;
  for (int i = 0; i < 7; ++i)
    for (int j = i + 1; j < 7; ++j) {
      I[k] = i;
      J[k++] = j;
    }
  for (auto &m : masks)
    cin >> m;
  while (cin >> r >> s) {
    stages = ::count = okay = wins = 0;
    rows(0, 2 * s, up(5 * r - s, 4));
    cout << r << " " << s << " " << stages << " " << ::count << " " << okay
         << " " << wins;
    if (okay)
      for (int w : later)
        cout << " " << w;
    if (wins)
      for (int w : base)
        cout << " " << w;
    cout << endl;
  }
}
