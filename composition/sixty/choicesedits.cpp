// Exempt every spent-only branch. Free choice at the last two levels.
// The terminal test always uses entire accepting sets.
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using B = bitset<320>;
vector<array<int, 3>> tree;
array<B, 28> yes;
vector<B> reject, forced;
long long limit, visits, checks;
bool stop(B x) {
  for (auto &r : reject)
    if ((x & r).none())
      return true;
  return false;
}
bool one(B x, B u) {
  if (u.none() || stop(x))
    return true;
  if (!stop(u))
    return false;
  for (auto &q : yes) {
    if (((u & ~q).none() || stop((x & ~q) | u)) &&
        ((u & q).none() || stop((x & q) | u)))
      return true;
  }
  return false;
}
bool two(B x, B u) {
  ++checks;
  int count = 0;
  for (auto &r : forced)
    if ((u & r).any() && ++count > 2)
      return false;
  for (auto &q : yes)
    if (one((x & ~q) | u, u & ~q) && one((x & q) | u, u & q))
      return true;
  return false;
}
bool go(B x, B u, int k, int t, int d) {
  if (++visits > limit)
    throw visits;
  if (u.none() || stop(x))
    return true;
  if (t == 2)
    return two(x, u);
  auto [a, l, r] = tree.at(k);
  if (a < 0)
    return true;
  for (int j = 0; j < 28; ++j) {
    int b = d - (j != a);
    if (b < 0)
      continue;
    B q = yes[j];
    if (go((x & ~q) | u, u & ~q, l, t - 1, b) &&
        go((x & q) | u, u & q, r, t - 1, b))
      return true;
  }
  return false;
}
int main() {
  int m, n, P, t;
  cin >> m >> n >> P >> t;
  assert(m <= 320);
  B all;
  reject.resize(n);
  forced.resize(n);
  for (int j = 0; j < m; ++j) {
    int b, x;
    cin >> b >> x;
    all.set(j);
    for (int k = 0; k < 28; k++)
      if ((x >> k) & 1)
        yes[k].set(j);
    for (int k = 0; k < n; k++) {
      if (!((b >> k) & 1))
        reject[k].set(j);
      if (b == (1 << k))
        forced[k].set(j);
    }
  }
  tree.resize(P);
  for (auto &z : tree)
    for (auto &a : z)
      cin >> a;
  int edits;
  while (cin >> edits >> limit) {
    visits = checks = 0;
    int pos = 0, neg = 0, j = 0;
    try {
      for (; j < 28; j++) {
        auto [a, l, r] = tree[0];
        int d = edits - (a != j);
        if (go(all, all & yes[j], r, t - 1, d))
          pos |= 1 << j;
        if (go(all, all & ~yes[j], l, t - 1, d))
          neg |= 1 << j;
      }
    } catch (long long) {
    }
    cout << edits << " " << j << " " << pos << " " << neg << " " << visits
         << " " << checks << endl;
  }
}
