// Programme values 1..66. A missing input is already billed at the initial cut.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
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
bool early;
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
vector<pair<int, B>> path;
bool visit(B left, B live, B out, int spent, int room) {
  if (!left) {
    if (spent != n)
      return false;
    for (int i : outputs) {
      out &= ~bit(i);
      live &= ~bit(i);
      if (early)
        room -= max(0, pop(live) - cap);
      else
        room -= pop(out);
    }
    return room >= 0;
  }
  Key key{left, out, spent};
  if (auto t = seen.find(key); t != seen.end() && t->second >= room)
    return false;
  int before = pop(live);
  for (auto [i, old] : getstate(left, live).edges) {
    B keep = out & ~args[i];
    if ((keep != out && spent < n) || before - pop(keep) > cap)
      continue;
    B after = (live & ~old) | bit(i);
    int need = pop(after) - cap;
    bool start = pop(keep) < need;
    if (start && spent == n)
      continue;
    for (B mask = start ? after & ~keep : B(1); mask; mask &= mask - 1) {
      B newout = keep | (start ? (mask & -mask) : 0);
      // A voluntary return is a choice only after the final start.
      for (B s = newout;; s = (s - 1) & newout) {
        if (pop(s) >= need && room >= pop(s) &&
            visit(left ^ bit(i), after, s, spent + start, room - pop(s))) {
          path.emplace_back(i, s);
          return true;
        }
        if (!early || !s || spent < n)
          break;
      }
    }
  }
  seen[key] = room;
  return false;
}
void solve(int C, bool opt, int hi) {
  cap = C;
  early = opt;
  n = 17 - cap;
  seen.clear();
  int lo = -1;
  vector<pair<int, B>> best;
  B start = 0;
  while (lo + 1 < hi) {
    int bound = best.empty() ? hi : (lo + hi) / 2;
    bool found = false;
    for (B mask = cap == 14 ? initial : B(1); mask; mask &= mask - 1) {
      B q = cap == 14 ? mask & -mask : 0;
      path.clear();
      if (visit(full, initial, q, pop(q), bound - pop(q))) {
        found = true;
        start = q;
        best = path;
        hi = bound;
        break;
      }
    }
    if (!found) {
      assert(!best.empty());
      lo = bound;
    }
  }
  cout << cap << " " << early << " " << hi << " " << seen.size() << " "
       << U(start) << endl;
  reverse(best.begin(), best.end());
  for (auto [i, z] : best)
    cout << i << " " << U(z) << " " << U(z >> 64) << endl;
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
  solve(14, false, 89);
  solve(15, true, 46);
}
