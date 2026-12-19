// Two early mixed gates with raw corrections. Project onto one producer.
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
  vector<vector<M>> one, twice;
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
    a.twice.resize(N);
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
    for (auto &[key, mask] : a.both)
      a.twice[key.second].push_back(mask);
    for (auto &row : a.one) {
      sort(row.begin(), row.end());
      row.erase(unique(row.begin(), row.end()), row.end());
    }
  }
  long long pairs = 0, doublechecks = 0, under = 0;
  int best = 99, strong = 99;
  vector<int> proof;
  for (int p = 0; p < P; p++) {
    int tail, n;
    cin >> tail >> n;
    vector<int> need(n);
    for (auto &k : need)
      cin >> k;
    for (int h = 0; h < H; h++) {
      auto &a = arms[h];
      int bad = 0;
      for (int k : need)
        if (a.deps[k] == absent && ++bad > 2)
          break;
      if (bad > 2)
        continue;
      for (int v : need) {
        if (!a.deps[v] || a.one[v].empty())
          continue;
        for (int w : need) {
          if (w >= v || !a.deps[w] || a.one[w].empty() ||
              int(a.deps[v] == absent) + int(a.deps[w] == absent) != bad)
            continue;
          M fixed = 0;
          for (int k : need)
            if (k != v && k != w)
              fixed |= a.deps[k];
          if (tail + __builtin_popcountll(fixed) > 27)
            continue;
          auto score = [&](int i, int j, bool both) {
            for (M x : (both ? a.twice[i] : a.one[i]))
              for (M y : a.one[j]) {
                int t = tail + __builtin_popcountll(fixed | x | y);
                if (both) {
                  doublechecks++;
                  if (t < strong) {
                    strong = t;
                    proof = {p, h, i, j};
                  }
                  if (t <= 26)
                    under++;
                } else {
                  pairs++;
                  best = min(t, best);
                }
              }
          };
          score(v, w, false);
          score(v, w, true);
          score(w, v, true);
        }
      }
    }
  }
  cout << best << " " << strong << " " << pairs << " " << doublechecks << " "
       << under;
  for (auto j : proof)
    cout << " " << j;
  cout << endl;
}
