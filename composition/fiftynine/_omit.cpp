// Weights avoiding every pair collision, with all one-address failures
// and the full installation tested together. Packed dot products are exact.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;

using Charge = int64_t;
using Values = array<Charge, 8>;
using W = array<int, 8>;
int n;
array<W, 8> shifts;
vector<Values> vectors, cuts;
W w;
int64_t checked, untried, full;
Charge dot(const Values &u) {
  Charge y = 0;
  for (int j = 0; j < 8; j++)
    y += u[j] * w[j];
  return y;
}
bool ok() {
  ++checked;
  for (int g = 1; g < 8; g++) {
    bool less = false;
    for (int j = 0; j < 8; j++) {
      int v = w[shifts[g][j]];
      if (w[j] == v)
        continue;
      less = w[j] < v;
      break;
    }
    if (!less)
      return false;
  }
  ++untried;
  for (const auto &q : cuts)
    if (!dot(q))
      return false;
  ++full;
  // Compare all 371 entries by open addressing. The keys, not just
  // the table positions, must agree for a collision.
  array<Charge, 1024> keys;
  array<int, 1024> index;
  for (int lost = -1; lost < 8; lost++) {
    if (lost >= 0 && !w[lost])
      continue;
    index.fill(-1);
    for (int i = 0; i < n; i++) {
      auto &a = vectors[i];
      Charge h = dot(a) - (lost < 0 ? 0 : a[lost] * w[lost]);
      int z = (uint64_t(h) * 0x9e3779b97f4a7c15ull) >> 54;
      while (index[z] >= 0 && keys[z] != h)
        z = (z + 1) % 1024;
      if (index[z] >= 0) {
        Values q;
        for (int k = 0; k < 8; k++)
          q[k] = k == lost ? 0 : a[k] - vectors[index[z]][k];
        assert(dot(q) == 0);
        cuts.push_back(q);
        return false;
      }
      keys[z] = h;
      index[z] = i;
    }
  }
  return true;
}

array<int, 4> sides[2] = {{0, 1, 3, 5}, {2, 4, 6, 7}};
vector<Values> req[2];
vector<W> halves[2][65];
void prepare() {
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < i; ++j) {
      Values t;
      for (int k = 0; k < 8; k++)
        t[k] = vectors[i][k] - vectors[j][k];
      for (int s = 0; s < 2; s++) {
        auto &ex = sides[1 - s];
        if (any_of(ex.begin(), ex.end(), [&](int k) { return t[k] != 0; }))
          continue;
        req[s].push_back(t);
      }
    }
}
void lists(int s, int m) {
  auto &H = halves[s][m];
  w.fill(0);
  auto [a, b, c, d] = sides[s];
  // A difference supported on each disjoint pair requires both entries.
  for (int x = 1; x < m; x++)
    for (int y = 1; x + y < m; y++)
      for (int z = 1; x + y + z < m; z++) {
        w[a] = x;
        w[b] = y;
        w[c] = z;
        w[d] = m - x - y - z;
        bool pass = true;
        for (auto &t : req[s]) {
          Charge q = dot(t);
          if (!q || q == x * t[a] || q == y * t[b] || q == z * t[c] ||
              q == w[d] * t[d]) {
            pass = false;
            break;
          }
        }
        if (pass)
          H.push_back(w);
      }
}
bool combine(int m) {
  for (int i = 10; i + 10 <= m; i++) {
    for (auto &a : halves[0][i])
      for (auto &b : halves[1][m - i]) {
        for (int j = 0; j < 8; j++)
          w[j] = a[j] + b[j];
        if (ok())
          return true;
      }
  }
  return false;
}
int main() {
  cin >> n;
  assert(n == 371);
  for (auto &p : shifts)
    for (int &x : p)
      cin >> x;
  vectors.resize(n);
  for (auto &p : vectors)
    for (auto &x : p)
      cin >> x;
  assert(cin);

  prepare();
  cout << "restrictions " << req[0].size() << " " << req[1].size() << endl;
  for (int m = 4; m <= 54; m++) {
    lists(0, m);
    lists(1, m);
    assert(halves[0][m].size() == halves[1][m].size());
    if (m < 10)
      assert(halves[0][m].empty());
    cout << "half " << m << " " << halves[0][m].size() << endl;
    if (m < 10)
      continue;
    checked = untried = full = 0;
    bool yes = combine(m + 10);
    cout << "bill " << m + 10 << " " << checked << " " << untried << " " << full
         << " " << cuts.size();
    if (yes)
      for (int x : w)
        cout << " " << x;
    cout << endl;
    if (yes)
      break;
  }
}
