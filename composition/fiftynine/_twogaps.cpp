// Two simultaneous linear equations for each prohibited pair of agreements.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using K = int64_t;
using W = array<int, 8>;
using V = array<K, 8>;
using D = array<int, 30>;
W wt, perm[8], holes[37];
V points[371];
D M, L[30], R[240];
K readout[37][371];
struct Rule {
  V x, y;
};
vector<Rule> saved;
K dot(const V &v) {
  K t = 0;
  for (int k = 0; k < 8; k++)
    t += wt[k] * v[k];
  return t;
}
long long visits = 0, canonical = 0, full = 0;
K p[4096], q[4096];
int a0[4096], a1[4096], when[4096], epoch = 0;
vector<pair<int, int>> pairs;
bool actual() {
  ++full;
  for (int h = 0; h < 37; h++)
    for (int x = 0; x < 371; x++) {
      K z = 0;
      for (int i = 0; i < 8; i++)
        if (holes[h][i])
          z += wt[i] * points[x][i];
      readout[h][x] = z;
    }
  for (int z = 0; z < int(pairs.size()); z++) {
    auto [i, j] = pairs[z];
    ++epoch;
    if (epoch >= 1000000000) {
      fill_n(when, 4096, 0);
      epoch = 1;
    }
    auto key = [](K x, K y) {
      uint64_t v = uint64_t(x) * 0x9e3779b97f4a7c15ull +
                   uint64_t(y) * 0xbf58476d1ce4e5b9ull;
      int k = int(v >> 52);
      while (when[k] == epoch && (p[k] != x || q[k] != y))
        k = (k + 1) % 4096;
      return k;
    };
    for (int l = 0; l < 30; l++)
      for (int h = 0; h < 37; h++) {
        K x = readout[h][L[l][i]], y = readout[h][L[l][j]];
        int k = key(x, y);
        when[k] = epoch;
        p[k] = x;
        q[k] = y;
        a0[k] = l;
        a1[k] = h;
      }
    for (int r = 0; r < 240; r++)
      for (int b = 0; b < 37; b++) {
        K x = readout[b][R[r][i]], y = readout[b][R[r][j]];
        int k = key(x, y);
        if (when[k] != epoch)
          continue;
        int h = a1[k], l = a0[k];
        auto eq = [&](int t) {
          V v;
          for (int m = 0; m < 8; m++)
            v[m] = points[L[l][t]][m] * holes[h][m] -
                   points[R[r][t]][m] * holes[b][m];
          return v;
        };
        V u = eq(i), v = eq(j);
        assert(!dot(u) && !dot(v));
        if (u == V{})
          swap(u, v);
        if (u == V{}) {
          cout << "all " << i << " " << j << " " << l << " " << h << " " << r
               << " " << b << endl;
          exit(0);
        }
        cout << "cut " << i << " " << j << " " << l << " " << h << " " << r
             << " " << b << "\n";
        saved.push_back({u, v});
        swap(pairs[z], pairs[z / 2]);
        return false;
      }
  }
  cout << "success";
  for (int t : wt)
    cout << " " << t;
  cout << endl;
  return true;
}
bool allow(bool restrict0) {
  visits++;
  if (restrict0)
    for (int j = 1; j < 8; j++) {
      for (int k = 0; k < 8; k++) {
        int v = wt[perm[j][k]];
        if (wt[k] != v) {
          if (wt[k] > v)
            return false;
          break;
        }
      }
    }
  canonical++;
  for (int j = 0; j < int(saved.size()); ++j) {
    auto &c = saved[j];
    if (!dot(c.x) && !dot(c.y)) {
      swap(saved[j / 2], saved[j]);
      return false;
    }
  }
  return actual();
}
bool solve(int t, int n, int low) {
  if (t == 7) {
    wt[t] = n;
    return allow(true);
  }
  for (int u = low; u * (8 - t) <= n || (t && u + (7 - t) * low <= n); u++) {
    wt[t] = u;
    if (solve(t + 1, n - u, t ? low : u))
      return true;
  }
  return false;
}
int main(int argc, char **argv) {
  assert(argc >= 3);
  int n;
  cin >> n;
  assert(n == 371);
  for (auto &p : perm)
    for (int &x : p)
      cin >> x;
  for (auto &v : points)
    for (K &x : v)
      cin >> x;
  for (auto &a : holes)
    for (int &x : a)
      cin >> x;
  for (auto &a : L)
    for (int &x : a)
      cin >> x;
  for (auto &a : R)
    for (int &x : a)
      cin >> x;
  for (int &x : M)
    cin >> x;
  assert(cin);
  for (int i = 0; i < 30; i++)
    for (int j = i + 1; j < 30; j++)
      if (!(M[i] & M[j]))
        pairs.emplace_back(i, j);
  int low = atoi(argv[1]);
  assert(atoi(argv[2]) <= 100);
  if (low < 0) {
    mt19937 gen(300);
    for (int t = 0; t < 100000; t++) {
      int u = 14 + t / 2000;
      for (int &q : wt)
        q = 1 + gen() % u;
      if (allow(false))
        break;
    }
    cout << "trial " << visits << " " << canonical << " " << full << endl;
    return 0;
  }
  for (int h = 8 * low; h <= atoi(argv[2]); h++) {
    visits = canonical = full = 0;
    bool win = solve(0, h, low);
    cout << "bill " << h << " " << visits << " " << canonical << " " << full
         << " " << saved.size() << endl;
    if (win)
      break;
  }
}
