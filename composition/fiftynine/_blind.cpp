// Each of the 371 records may lose any one coordinate, independently in the two
// competing explanations.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using Z = int64_t;
using V = array<Z, 8>;
using W = array<int, 8>;
using F = array<int, 4>;
int n;
vector<V> P, D[2], cuts;
int half[2][4] = {{0, 1, 3, 5}, {2, 4, 6, 7}};
array<W, 8> shift0;
vector<W> H[2][256];
Z dot(const V &r, const W &w) {
  Z z = 0;
  for (int k = 0; k < 8; k++)
    z += r[k] * w[k];
  return z;
}
long long tested = 0, pairs0 = 0, full = 0;
bool passes(W w) {
  pairs0++;
  for (int i = 1; i < 8; i++) {
    bool low = false;
    for (int k = 0; k < 8; k++) {
      if (w[k] != w[shift0[i][k]]) {
        low = w[k] < w[shift0[i][k]];
        break;
      }
    }
    if (!low)
      return false;
  }
  tested++;
  for (auto &r : cuts)
    if (!dot(r, w))
      return false;
  full++;
  // A common scalar across different vector names is a collision.
  static array<Z, 8192> key;
  static array<int, 8192> index, seen;
  static int stamp = 0;
  stamp++;
  for (int i = 0; i < int(P.size()); i++) {
    Z x = dot(P[i], w);
    int z = (uint64_t(x) * 0x9e3779b97f4a7c15ull) >> 51;
    while (seen[z] == stamp && key[z] != x)
      z = (z + 1) % 8192;
    if (seen[z] == stamp) {
      if (index[z] / 9 == i / 9)
        continue;
      V r;
      for (int k = 0; k < 8; k++)
        r[k] = P[index[z]][k] - P[i][k];
      assert(!dot(r, w));
      cuts.push_back(r);
      return false;
    }
    seen[z] = stamp;
    key[z] = x;
    index[z] = i;
  }
  cout << "winner";
  for (int x : w)
    cout << " " << x;
  cout << endl;
  return true;
}
bool combine(int m) {
  for (int i = 16; i <= m - 16; i++)
    for (auto &a : H[0][i]) {
      if (a[0] > min({a[1], a[3], a[5]}))
        continue;
      for (auto &b : H[1][m - i]) {
        if (a[0] > min({b[2], b[4], b[6], b[7]}))
          continue;
        W w = a;
        for (int k : half[1])
          w[k] = b[k];
        if (passes(w))
          return true;
      }
    }
  return false;
}

int main() {
  cin >> n;
  assert(n == 371);
  for (auto &u : shift0)
    for (int &x : u)
      cin >> x;
  for (int j = 0; j < n; j++) {
    V t;
    for (Z &x : t)
      cin >> x;
    for (int k = -1; k < 8; k++) {
      P.push_back(t);
      if (k >= 0)
        P.back()[k] = 0;
    }
  }
  assert(cin);
  set<V> D0;
  for (int i = 0; i < int(P.size()); i++)
    for (int j = 0; j < i / 9 * 9; j++) {
      V r;
      Z g = 0;
      int m = 0;
      for (int k = 0; k < 8; k++) {
        r[k] = P[i][k] - P[j][k];
        if (r[k])
          m |= 1 << k;
      }
      if ((m & 0x2b) && (m & 0xd4))
        continue;
      for (auto x : r)
        g = gcd(g, x);
      assert(g);
      if (r[__builtin_ctz(m)] < 0)
        g = -g;
      for (auto &x : r)
        x /= g;
      D0.insert(r);
    }
  for (auto &t : D0) {
    int s = (t[0] || t[1] || t[3] || t[5]) ? 0 : 1;
    D[s].push_back(t);
  }
  cout << "rules " << D[0].size() << " " << D[1].size() << endl;
  for (int h = 4; h <= 56; h++) {
    for (int s = 0; s < 2; s++) {
      auto [a, b, c, d] = half[s];
      W w{};
      for (int x = 1; x + 3 <= h; x++)
        for (int y = 1; x + y + 2 <= h; y++)
          for (int z = 1; x + y + z + 1 <= h; z++) {
            w[a] = x;
            w[b] = y;
            w[c] = z;
            w[d] = h - x - y - z;
            bool ok = true;
            for (auto &q : D[s])
              if (!(q[a] * x + q[b] * y + q[c] * z + q[d] * w[d])) {
                ok = false;
                break;
              }
            if (ok)
              H[s][h].push_back(w);
          }
    }
    assert(H[0][h].size() == H[1][h].size());
    cout << "half " << h << " " << H[0][h].size() << endl;
  }

  for (int m = 32; m <= 56 + 16; m++) {
    tested = pairs0 = full = 0;
    bool found = combine(m);
    cout << "bill " << m << " " << pairs0 << " " << tested << " " << full << " "
         << cuts.size() << endl;
    if (found)
      break;
  }
}
