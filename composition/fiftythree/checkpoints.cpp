// Forward and reverse closures for the two ordered sign-sensitive reads.
// All fixed calls count zero. Reverse search permits a final payment at k=16.
#include "loans.hpp"
#include <deque>
#include <unordered_map>
using namespace loans;

namespace {
struct Hash {
  size_t operator()(const State &s) const {
    size_t h = s.n + 49 * s.k;
    for (int i = 0; i < s.n + s.m; i++)
      h = (h ^ (s.v[i] + 1)) * 0x9e3779b97f4a7c15ull;
    return h ^ (h >> 37);
  }
};
struct Same {
  bool operator()(const State &s, const State &t) const {
    return t.k == s.k && t.n == s.n && t.m == s.m &&
           equal(t.v, t.v + t.n + t.m, s.v);
  }
};

void reverse_moves(const State &t, auto add) {
  if (t.k > 0) {
    Move z = seq[t.k - 1];
    Move b{3 - z.n, z.c, z.b, z.a};
    if (!t.missing(b) && !t.blocked(b.c, b.a, b.n == 2 ? b.b : -1) &&
        (b.n == 2 || !t.blocked(b.b, b.a))) {
      State a = t;
      a.act(b);
      a.k--;
      add(a, 0);
    }
  }
  // Before a return the greedy fixed word must have been stalled.
  for (int i = 0; i < t.n; i++) {
    int a = t.v[i];
    if (protect[a])
      continue;
    for (int k = 0; k < i; k++) {
      int b = t.v[k];
      if (protect[b])
        continue;
      int v = join(a, b);
      if (v < 0 || t.blocked(v, a, b))
        continue;
      State x = t;
      x.act({2, a, b, v});
      x.open(v);
      State y = x;
      y.step();
      if (y.k == x.k)
        add(x, 1);
    }
  }
  if (t.k >= 16)
    return;
  // Before a later opening there must have been a missing input.
  Move y = seq[t.k];
  for (int j = t.n; j < t.n + t.m; j++) {
    int x = t.v[j];
    if ((j != t.n && x == t.v[j - 1]) || !t.has(x))
      continue;
    for (int k = 0; k < 3; k++)
      for (auto [a, b] : spl[fac(x, k)]) {
        int h = repl(x, k, a), q = repl(x, k, b);
        if (protect[h] || protect[q] || column(h) == column(q) ||
            t.blocked(h, x) || t.blocked(q, x))
          continue;
        if (h == y.a || q == y.a || (y.n == 2 && (h == y.b || q == y.b)) ||
            t.owes(h) || t.owes(q))
          continue;
        State l = t;
        l.close(x);
        l.act({1, x, h, q});
        if (l.missing(y))
          add(l, 1);
      }
  }
}

void search(const State &root, bool back, int stop, bool export_roots = false) {
  unordered_map<State, int, Hash, Same> seen;
  deque<pair<const State *, int>> pq;
  long edges = 0;
  int sites[17] = {};
  auto insert = [&](State &t, int d, bool early) {
    auto [it, ok] = seen.insert({t, d});
    if (ok || it->second > d) {
      it->second = d;
      if (early)
        pq.push_front({&it->first, d});
      else
        pq.push_back({&it->first, d});
    }
  };
  State r = root;
  insert(r, !back, false);
  map<pair<int, int>, int> counts;
  while (!pq.empty()) {
    auto [s, d] = pq.front();
    pq.pop_front();
    auto &t = *s;
    if (seen.at(t) != d)
      continue;
    sites[t.k]++;
    if (back) {
      if (t.k <= stop) {
        cout << "through " << d << " " << t.m << "\n";
        return;
      }
      reverse_moves(t, [&](State &q, int u) {
        edges++;
        insert(q, d + u, u == 0);
      });
    } else if (t.k >= stop) {
      assert(t.k == stop);
      if (export_roots) {
        assert(t.n + t.m == 28);
        cout << d << " " << t.m;
        for (int a = 0; a < 28; a++)
          cout << " " << t.v[a];
        cout << "\n";
      }
      counts[{d, t.m}]++;
    } else {
      t.branches(true, [&](State &q, Move) {
        q.step();
        edges++;
        insert(q, d + 1, false);
      });
    }
  }
  if (export_roots)
    return;
  cout << "closed " << seen.size() << " " << edges << "\n";
  for (int l = 0; l <= 16; l++)
    if (sites[l])
      cout << "states " << l << " " << sites[l] << "\n";
  for (auto [p, n] : counts)
    cout << "cost " << p.first << " " << p.second << " " << n << "\n";
}
} // namespace
int main() {
  setup();
  int j;
  cin >> j;
  if (j <= 0)
    search(first, false, 5, j < 0);
  else {
    State root;
    cin >> root.n;
    root.k = 16;
    for (int j = 0; j < root.n; j++)
      cin >> root.v[j];
    assert(cin && root.n == 31 && j >= 7 && j <= 15);
    search(root, true, j);
  }
}
