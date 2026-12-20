#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
struct Vec {
  unsigned a, b;
  void plus(Vec v) {
    unsigned z = ~(a | b), t = ~(v.a | v.b);
    unsigned x = (z & v.a) | (a & t) | (b & v.b);
    b = (z & v.b) | (b & t) | (a & v.a);
    a = x;
  }
};
using Mat = array<Vec, 17>;
int rank3(Mat a) {
  Vec piv[17] = {};
  int n = 0;
  for (auto v : a)
    while (v.a | v.b) {
      int i = __builtin_ctz(v.a | v.b);
      if (v.b >> i & 1)
        swap(v.a, v.b);
      if (!(piv[i].a | piv[i].b)) {
        piv[i] = {v.b, v.a};
        n++;
        break;
      }
      v.plus(piv[i]);
    }
  return n;
}
struct Move {
  int m, c, j, i, e;
  Vec v;
};
using Frame = array<Mat, 8>;
vector<Move> moves;
vector<int> chosen;
long long trials;
bool solve(const Frame &f, array<int, 8> r, int n, int left, int first) {
  int total = 0, must = 0;
  for (int h = 0; h < 8; h++) {
    if (r[h] > n)
      return false;
    if (r[h] == n)
      must |= 1 << h;
    total += r[h];
  }
  if (!total)
    return true;
  if (total > left || !n)
    return false;
  for (int a = first; a < (int)moves.size(); a++) {
    auto t = moves[a];
    if (t.c > left)
      break;
    if ((t.m & must) != must)
      continue;
    int gain = 0;
    for (int h = 0; h < 8; h++)
      gain += (t.m >> h & 1) && r[h];
    if (total - gain > left - t.c)
      continue;
    Frame g = f;
    auto q = r;
    trials++;
    bool ok = true;
    for (int h = 0; h < 8; h++)
      if (t.m >> h & 1) {
        g[h][t.j].plus(t.v);
        q[h] = 17 - rank3(g[h]);
        if (q[h] >= n || (left == total && q[h] != r[h] - 1)) {
          ok = false;
          break;
        }
      }
    if (!ok)
      continue;
    chosen.push_back(a);
    if (solve(g, q, n - 1, left - t.c, (a | 1) + 1))
      return true;
    chosen.pop_back();
  }
  return false;
}
int main() {
  int n, budget;
  while (cin >> n >> budget) {
    Frame f = {};
    array<int, 8> r;
    int low = 0;
    for (int h = 0; h < 8; h++) {
      for (auto &col : f[h])
        cin >> col.a >> col.b;
      r[h] = 17 - rank3(f[h]);
      low += r[h];
    }
    int z;
    cin >> z;
    moves.clear();
    for (int i = 0; i < z; i++) {
      Move t;
      cin >> t.j >> t.i >> t.m >> t.v.a;
      t.v.b = 0;
      t.c = __builtin_popcount(t.m);
      t.e = 1;
      moves.push_back(t);
      t.e = -1;
      swap(t.v.a, t.v.b);
      moves.push_back(t);
    }
    stable_sort(moves.begin(), moves.end(),
                [](auto u, auto v) { return u.c < v.c; });
    for (int k = n; k <= max(n, 8); k++) {
      trials = 0;
      chosen.clear();
      int w = low;
      for (; w < budget; w++)
        if (solve(f, r, k, w, 0))
          break;
      cout << k << " " << w << " " << trials << " " << chosen.size();
      for (int a : chosen) {
        auto t = moves[a];
        cout << " " << t.j << " " << t.i << " " << t.m << " " << t.e;
      }
      cout << "\n";
      if (chosen.size())
        budget = w;
      if (budget == low || k >= budget - 1)
        break;
    }
    cout << "-1\n";
  }
}
