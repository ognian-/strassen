// Joint scheduling and eviction with a fixed budget of nonresident intervals.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <unordered_set>
using namespace std;
using P = unsigned long long;
using V = __uint128_t;
int wt(V x) { return __builtin_popcountll(x) + __builtin_popcountll(x >> 64); }
int trailing(V x) {
  return P(x) ? __builtin_ctzll(x) : 64 + __builtin_ctzll(x >> 64);
}
V bit(int j) { return V(1) << j; }
V arg[64];
P users[83];
int seq[64];
struct Row {
  P left;
  V absent;
  int budget;
  bool operator==(const Row &x) const {
    return left == x.left && absent == x.absent && budget == x.budget;
  }
};
struct Hash {
  size_t operator()(const Row &r) const {
    return r.left * 317 + r.budget + P(r.absent) * 65413 +
           P(r.absent >> 64) * 7907;
  }
};
unordered_set<Row, Hash> seen;
bool solve(P left, V live, V absent, int budget) {
  if (!left)
    return true; // <= 6 remaining outputs, all fit
  if (!seen.insert({left, absent, budget}).second)
    return false;
  int room = 16 - wt(live ^ absent);
  if (room < 0) {
    if (!budget)
      return false;
    for (V p = live ^ absent; p; p &= p - 1)
      if (solve(left, live, absent | (p & -p), budget - 1))
        return true;
    return false;
  }
  P ready = 0;
  V drop[64] = {};
  for (P p = left; p; p &= p - 1) {
    int i = __builtin_ctzll(p);
    if ((arg[i] & live) != arg[i])
      continue;
    ready |= 1ull << i;
    for (V z = arg[i]; z; z &= z - 1) {
      int j = trailing(z);
      if ((users[j] & (left | (1ull << 63))) == (1ull << i))
        drop[i] |= bit(j);
    }
    // Any resident last use can move to the front. Until its old
    // position, a released register is replaced by the new result.
    if (drop[i] && !(arg[i] & absent)) {
      seq[__builtin_popcountll(left) - 1] = 19 + i;
      return solve(left ^ (1ull << i), (live ^ drop[i]) | bit(19 + i), absent,
                   budget);
    }
  }
  for (P p = ready; p; p &= p - 1) {
    int i = __builtin_ctzll(p);
    int lack = wt(arg[i] & absent) - room;
    if (lack > budget)
      continue;
    seq[__builtin_popcountll(left) - 1] = 19 + i;
    auto go = [&](V evict) {
      return solve(left ^ (1ull << i), (live ^ drop[i]) | bit(19 + i),
                   (absent & ~arg[i]) | evict, budget - wt(evict));
    };
    if (lack <= 0) {
      if (go(0))
        return true;
      continue;
    }
    for (V a = (live ^ absent) & ~arg[i]; a; a &= a - 1) {
      if (lack == 1) {
        if (go(a & -a))
          return true;
      } else
        for (V b = a & (a - 1); b; b &= b - 1)
          if (go((a & -a) | (b & -b)))
            return true;
    }
  }
  return false;
}
int main() {
  int n, budget, outs;
  while (cin >> n >> budget >> outs) {
    assert(budget <= 2 && n < 63 && outs < 16);
    fill(users, users + 83, 0);
    for (int j = 0, x; j < outs; j++) {
      cin >> x;
      users[x] = 1ull << 63;
    }
    V live = 0;
    for (int i = 0; i < n; i++) {
      arg[i] = 0;
      for (int k = 0, x; k < 2; k++) {
        cin >> x;
        arg[i] |= bit(x);
        users[x] |= 1ull << i;
        if (x < 19)
          live |= bit(x);
      }
    }
    seen.clear();
    bool ok = solve((1ull << n) - 1, live, 0, budget);
    cout << seen.size() << " " << ok;
    if (ok)
      for (int j = n - 1; j >= 0; j--)
        cout << " " << seq[j];
    cout << endl;
  }
}
