// Projection costs for one unmatched mixed gate. Raw dependency masks
// are unioned before counting, even when a missing name is in the library.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using V = array<int, 8>;
using M = uint64_t;
struct Arm {
  vector<M> deps;
  vector<vector<M>> one;
  map<pair<int, int>, M> both;
};
int main() {
  int N, H, P;
  cin >> N >> H >> P;
  vector<V> names(N);
  map<V, int> id;
  for (int i = 0; i < N; i++) {
    for (auto &x : names[i])
      cin >> x;
    id[names[i]] = i;
  }
  vector<Arm> arms(H);
  const M absent = ~M(0);
  auto sum = [&](int i, int j, int sign) {
    V v;
    int s = 0;
    for (int k = 0; k < 8; k++) {
      int x = names[i][k] + sign * names[j][k];
      if (!s && x)
        s = x > 0 ? 1 : -1;
      v[k] = s * x;
    }
    auto it = id.find(v);
    return it == id.end() ? -1 : it->second;
  };
  for (auto &a : arms) {
    a.deps.assign(N, absent);
    a.one.resize(N);
    int n;
    cin >> n;
    vector<int> raw(n);
    for (auto &i : raw) {
      cin >> i;
      cin >> a.deps[i];
    }
    for (int u : raw)
      for (int w : raw)
        for (int s : {1, -1}) {
          int v = sum(u, w, s);
          if (v < 0)
            continue;
          a.one[v].push_back(a.deps[u] | a.deps[w]);
          // A pair of corrections u+v,u-v must both occur.
          if (u == v)
            continue;
          int x = sum(u, v, 1), y = sum(u, v, -1);
          if (x >= 0 && y >= 0 && a.deps[x] != absent && a.deps[y] != absent)
            a.both[{u, v}] = a.deps[u] | a.deps[x] | a.deps[y];
        }
  }
  int best = 99, ordinary = 99, all = 99, wp = -1, l = -1, r = -1, u0 = -1,
      v0 = -1;
  long long both = 0, projections = 0, common = 0;
  for (int p = 0; p < P; p++) {
    int tail, n;
    cin >> tail >> n;
    vector<int> need(n);
    for (int &x : need)
      cin >> x;
    map<pair<int, int>, pair<int, int>> prices;
    for (int h = 0; h < H; h++) {
      auto &a = arms[h];
      int miss = -1;
      M total = 0;
      for (int x : need) {
        if (a.deps[x] == absent) {
          if (miss != -1) {
            miss = -2;
            break;
          }
          miss = x;
        } else
          total |= a.deps[x];
      }
      if (miss == -2)
        continue;
      if (miss == -1)
        ordinary = min(ordinary, tail + __builtin_popcountll(total));
      for (int v : need) {
        if ((miss != -1 && miss != v) || a.one[v].empty() || a.deps[v] == 0)
          continue;
        M rest = 0;
        for (int x : need)
          if (x != v)
            rest |= a.deps[x];
        for (M b : a.one[v]) {
          projections++;
          best = min(best, tail + __builtin_popcountll(rest | b));
        }
        if (a.both.empty())
          continue;
        for (int u : need) {
          auto it = a.both.find({u, v});
          if (it == a.both.end())
            continue;
          both++;
          pair<int, int> price = {
              tail + __builtin_popcountll(rest | it->second), h};
          auto pos = prices.emplace(make_pair(u, v), price);
          if (!pos.second)
            pos.first->second = min(pos.first->second, price);
        }
      }
    }
    for (auto &[key, a] : prices) {
      auto [u, v] = key;
      if (u > v || !prices.count({v, u}))
        continue;
      common++;
      auto b = prices.at({v, u});
      if (a.first + b.first + 1 < all) {
        all = a.first + b.first + 1;
        wp = p;
        l = a.second;
        r = b.second;
        u0 = u;
        v0 = v;
      }
    }
  }
  cout << ordinary << " " << best << " " << projections << " " << both << " "
       << common << " " << all << " " << wp << " " << l << " " << r << " " << u0
       << " " << v0 << endl;
}
