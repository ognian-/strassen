#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using U = unsigned;
int stamp[1 << 24], value[1 << 24], chosen[1 << 24], id;
vector<U> at[24];
int nodes, k;
int solve(U m) {
  if (!m || __builtin_popcount(m) < k)
    return 0;
  if (stamp[m] == id)
    return value[m];
  ++nodes;
  stamp[m] = id;
  int high = __builtin_popcount(m) / k;
  int pivot = 0, least = 100000;
  // A vertex whose remaining incident list is shortest minimizes branching.
  for (U t = m; t; t &= t - 1) {
    int v = __builtin_ctz(t), count = 0;
    for (auto r : at[v])
      if ((r & m) == r && ++count >= least)
        break;
    if (count < least) {
      least = count;
      pivot = v;
      if (!count)
        break;
    }
  }
  int best = 0;
  for (auto r : at[pivot]) {
    if ((r & m) != r)
      continue;
    int q = 1 + solve(m ^ r);
    if (q > best) {
      best = q;
      chosen[m] = r;
      if (best == high)
        return value[m] = best;
    }
  }
  int skip = solve(m ^ (1u << pivot));
  if (skip > best) {
    chosen[m] = 1u << pivot;
    best = skip;
  }
  return value[m] = best;
}
int main() {
  int n, h;
  while (cin >> n >> h) {
    ++id;
    nodes = 0;
    k = n + 1;
    for (auto &t : at)
      t.clear();
    for (int i = 0; i < h; i++) {
      U r;
      cin >> r;
      k = min(k, __builtin_popcount(r));
      for (U t = r; t; t &= t - 1)
        at[__builtin_ctz(t)].push_back(r);
    }
    U v = (1u << n) - 1;
    int q = solve(v);
    cout << nodes;
    while (q > 0) {
      U w = chosen[v];
      if (__builtin_popcount(w) > 1) {
        cout << " " << w;
        --q;
      }
      v ^= w;
    }
    cout << "\n";
  }
}
