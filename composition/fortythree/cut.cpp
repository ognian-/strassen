// Programme values 1..66. A missing input is already billed at the initial cut.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using B = __uint128_t;
using U = uint64_t;
B bit(int i) { return B(1) << i; }
int pop(B x) { return popcount(U(x)) + popcount(U(x >> 64)); }
int low(B x) { return U(x) ? countr_zero(U(x)) : 64 + countr_zero(U(x >> 64)); }
struct Key {
  B left, out;
  int spent;
  bool operator==(const Key &) const = default;
};
struct Hash {
  size_t operator()(Key q) const {
    U x = U(q.left >> 19) * 0x9e3779b97f4a7c15ULL ^
          U(q.out) * 0xc2b2ae3d27d4eb4fULL ^ U(q.out >> 64) * 131 ^ q.spent;
    return x ^ (x >> 31);
  }
};
struct Edge {
  int i;
  B old;
};
struct State {
  B live;
  vector<Edge> edges;
};
unordered_map<U, State> graph;
unordered_map<Key, int, Hash> seen;
B args[128], uses[128], full, initial;
vector<int> outputs;
int cap, n;

State &getstate(B left, B live) {
  auto [it, added] = graph.try_emplace(U(left >> 19));
  auto &s = it->second;
  if (added) {
    s.live = live;
    for (B v = left; v; v &= v - 1) {
      int i = low(v);
      if (args[i] & left)
        continue;
      B old = 0;
      for (B x = args[i]; x; x &= x - 1)
        if (!(uses[low(x)] & ((left ^ bit(i)) | 1)))
          old |= x & -x;
      s.edges.push_back({i, old});
    }
    stable_sort(s.edges.begin(), s.edges.end(),
                [](auto a, auto b) { return pop(a.old) > pop(b.old); });
  }
  assert(live == s.live);
  return s;
}
unordered_map<U, int> floors;
int floorcost(B left, B live) {
  if (!left)
    return 0;
  auto key = U(left >> 19);
  if (floors.count(key))
    return floors[key];
  int bound = 999;
  for (auto [i, old] : getstate(left, live).edges) {
    B next = (live & ~old) | bit(i);
    int cost = max(0, pop(next) - cap);
    if (cost <= 17 - cap)
      bound = min(bound, cost + floorcost(left ^ bit(i), next));
  }
  return floors[key] = bound;
}
B ban = 0; // No program value uses bit zero.
vector<pair<int, B>> path;
bool visit(B left, B live, B out, int spent, int room) {
  if (!left) {
    for (int i : outputs) {
      out &= ~bit(i);
      live &= ~bit(i);
      room -= max(0, pop(live) - cap);
    }
    return room >= 0;
  }
  if (floorcost(left, live) > room)
    return false;
  Key key{left, out, spent};
  if (auto t = seen.find(key); t != seen.end() && t->second >= room)
    return false;
  int before = pop(live);
  // Even if each successive operation releases two arguments, a cut
  // with d excess live values forces d-1, d-2, ... future charges.
  int d = max(0, before - cap);
  if (room < d * (d - 1) / 2)
    return false;
  for (auto [i, old] : getstate(left, live).edges) {
    B keep = out & ~args[i];
    if (before - pop(keep) > cap)
      continue;
    B after = (live & ~old) | bit(i);
    int need = pop(after) - cap;
    if (need > 17 - cap)
      continue;
    bool start = pop(keep) < need;
    if (start && spent == n)
      continue;
    for (B mask = start ? after & ~keep : B(1); mask; mask &= mask - 1) {
      B newout = keep | (start ? (mask & -mask) : 0);
      if (newout & ban)
        continue;
      for (B s = newout;; s = (s - 1) & newout) {
        if (pop(s) >= need && room >= pop(s) &&
            visit(left ^ bit(i), after, s, spent + start, room - pop(s))) {
          path.emplace_back(i, s);
          return true;
        }
        if (!s)
          break;
      }
    }
  }
  seen[key] = room;
  return false;
}
int main() {
  int m, r;
  cin >> m >> r;
  for (int i = 19; i < m + 19; i++) {
    int a, b;
    cin >> a >> b;
    args[i] = bit(a) | bit(b);
    uses[a] |= bit(i);
    uses[b] |= bit(i);
    full |= bit(i);
  }
  for (int j = 0; j < r; j++) {
    int i;
    cin >> i;
    outputs.push_back(i);
    uses[i] |= 1;
  }
  for (int j = 1; j < 19; j++)
    if (uses[j])
      initial |= bit(j);
  assert(pop(initial) == 15);

  while (cin >> cap >> n) {
    U lo, hi;
    cin >> lo >> hi;
    ban = B(lo) | (B(hi) << 64);
    seen.clear();
    floors.clear();
    int opt = floorcost(full, initial);
    cout << opt + 15 - cap << " " << floors.size() << " ";
    bool ok = false;
    B start = 0;
    if (opt < 999 && n >= 15 - cap) {
      for (B m = cap == 14 ? initial : B(1); m; m &= m - 1) {
        start = cap == 14 ? m & -m : 0;
        path.clear();
        if (!(start & ban) && visit(full, initial, start, pop(start), opt)) {
          ok = true;
          break;
        }
      }
    }
    cout << seen.size() << " " << ok;
    if (ok) {
      cout << " " << U(start);
      reverse(path.begin(), path.end());
      for (auto [i, z] : path)
        cout << " " << i << " " << U(z) << " " << U(z >> 64);
    }
    cout << endl;
  }
}
