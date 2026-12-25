// A singleton and five genuine column pairs. Five genuine row pairs.
// Enumerate signed equality classes of the five contrasts first.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdio>
#include <set>
#include <vector>
using namespace std;
using List = array<int, 5>;
List x, z, t;
array<List, 16> readings;
struct Edge {
  int code, mask;
  List signs;
};
vector<Edge> edges;
set<List> support;
List path;
long long trials, classes;
int chi(int a, int b) { return popcount(unsigned(a & b)) % 2 ? -1 : 1; }
bool consistent(List a, List b) {
  int piv[2] = {};
  for (int i = 0; i < 5; i++) {
    if (abs(a[i]) == abs(b[i])) {
      if (!a[i])
        return false;
      int j = a[i] != b[i];
      if (piv[j] && piv[j] != a[i])
        return false;
      piv[j] = a[i];
    }
    for (int k = 0; k < i; k++) {
      if ((a[i] == a[k]) != (b[i] == b[k]))
        return false;
      if (a[i] == -a[k] && b[i] == -b[k])
        return false;
    }
  }
  return !piv[0] || abs(piv[0]) != abs(piv[1]);
}
void rec(int n, int start, int used, int labels) {
  if (n == 5) {
    trials++;
    support.insert(path);
    return;
  }
  for (int j = start; j + 5 - n <= int(edges.size()); j++) {
    auto &e = edges[j];
    if (used & e.mask)
      continue;
    int mask = 0;
    for (int q = 0; q < 16; q++)
      if ((labels >> q) & 1) {
        bool pos = true, neg = true;
        for (int i = 0; i < 5; i++)
          if (int s = e.signs[i]) {
            int v = i == 4 ? 1 : 1 - 2 * (q >> i & 1);
            pos &= (s == v);
            neg &= (s == -v);
          }
        if (pos || neg)
          mask |= 1 << q;
      }
    if (!mask)
      continue;
    path[n] = e.code;
    rec(n + 1, j + 1, used | e.mask, mask);
  }
}
void solve(int n, int m, bool zero) {
  if (n < 5) {
    if (!zero) {
      t[n] = 0;
      solve(n + 1, m, true);
    }
    for (int i = 2; i <= m; i++) {
      t[n] = i;
      solve(n + 1, m, zero);
      t[n] = -i;
      solve(n + 1, m, zero);
    }
    t[n] = m + 1;
    solve(n + 1, m + 1, zero);
    return;
  }
  classes++;
  for (int i = 0; i < 5; i++)
    for (int y = 1; y < 16; y++) {
      readings[y][i] = chi(x[i], y) * (chi(x[i] ^ z[i], y) == 1 ? 1 : t[i]);
    }
  edges.clear();
  for (int y = 1; y < 16; y++)
    for (int w = y + 1; w < 16; w++) {
      if (!consistent(readings[y], readings[w]))
        continue;
      List signs = {};
      for (int i = 0; i < 5; i++)
        if (chi(x[i] ^ z[i], y ^ w) == -1)
          signs[i] = chi(x[i], y) * chi(z[i], w);
      edges.push_back({16 * y + w, (1 << y) | (1 << w), signs});
    }
  rec(0, 0, 0, 65535);
}
int main() {
  while (scanf("%d", &x[0]) == 1) {
    assert(scanf("%d", &z[0]) == 1);
    for (int i = 1; i < 5; i++)
      assert(scanf("%d%d", &x[i], &z[i]) == 2);
    support.clear();
    trials = classes = 0;
    solve(0, 1, false);
    printf("%lld %lld %zu\n", classes, trials, support.size());
    for (const auto &v : support) {
      for (int x : v)
        printf(" %d", x);
      puts("");
    }
  }
}
