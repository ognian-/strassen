// Reach a suffix-price threshold using the physical guards of LV.
// Asymmetric charges cancel on any fully balanced history.
#include "../fiftythree/loans.hpp"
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
using Distances = unordered_map<State, int, Hash, Same>;
unordered_map<uint64_t, int> fee;

uint64_t label(int x, int y) { return (uint64_t(min(x, y)) << 22) + max(x, y); }
int cost(int x, int y, bool opening) {
  auto it = fee.find(label(x, y));
  return it == fee.end() ? 1 : 1 + (opening ? it->second : -it->second);
}

void forward(const State &s, auto add) {
  s.branches(true, [&](State &t, Move z) {
    t.step();
    add(t, z.n == 2 ? cost(z.a, z.b, true) : cost(z.b, z.c, false));
  });
}

// As in LV, reverse a single operation. An incoming auxiliary edge can
// cross the price threshold even when the source has a much cheaper
// suffix on a different walk. Include every such edge.
void reverse_step(const State &t, int room, auto add) {
  // Reverse a fixed call. No constraints on the next step are added.
  Move z = seq[t.k - 1], prev{3 - z.n, z.c, z.b, z.a};
  if (t.k > 2 && !t.missing(prev) &&
      !t.blocked(prev.c, prev.a, prev.n == 2 ? prev.b : -1) &&
      (prev.n == 2 || !t.blocked(prev.b, prev.a))) {
    State p = t;
    p.act(prev);
    --p.k;
    add(p, 0);
  }
  // Reverse an auxiliary payment. Its predecessor must have stalled.
  for (int i = 0; i < t.n; i++) {
    int a = t.v[i];
    if (protect[a])
      continue;
    for (int j = 0; j < i; j++) {
      int b = t.v[j];
      if (protect[b])
        continue;
      int u = join(a, b);
      if (u < 0 || cost(a, b, false) > room || t.blocked(u, a, b))
        continue;
      State p = t;
      p.act({2, a, b, u});
      p.open(u);
      State r = p;
      r.step();
      if (r.k == p.k)
        add(p, cost(a, b, false));
    }
  }
  // Reverse a noninitial opening. The predecessor lacked a fixed input.
  if (t.k == 16)
    return;
  Move next = seq[t.k];
  for (int i = t.n; i < t.n + t.m; i++) {
    int u = t.v[i];
    if (!t.has(u) || (i != t.n && u == t.v[i - 1]))
      continue;
    for (int j = 0; j < 3; j++)
      for (auto [r, l] : spl[fac(u, j)]) {
        int a = repl(u, j, r), b = repl(u, j, l);
        if (protect[a] || protect[b] || cost(a, b, true) > room ||
            column(a) == column(b) || t.blocked(a, u) || t.blocked(b, u) ||
            t.owes(a) || t.owes(b))
          continue;
        if (a == next.a || b == next.a ||
            (next.n == 2 && (a == next.b || b == next.b)))
          continue;
        State p = t;
        p.close(u);
        p.act({1, u, a, b});
        if (p.missing(next))
          add(p, cost(a, b, true));
      }
  }
}

void scan(const State &goal, int cap, int r) {
  int f = cap - 1 - r;
  Distances seen[2];
  int dates[17] = {};
  int best = cap + 1;
  size_t pairs = 0;
  for (int dir = 0; dir <= 1; dir++) {
    auto &here = seen[dir];
    here.reserve(dir ? 1100000 : 5600000);
    int limit = dir ? r : f;
    vector<deque<const State *>> Q(limit + 1);
    auto insert = [&](const State &s, int d) {
      if (d > limit)
        return;
      auto [p, ok] = here.emplace(s, d);
      if (!ok && p->second <= d)
        return;
      p->second = d;
      Q[d].push_back(&p->first);
    };
    if (dir)
      insert(goal, 0);
    else
      insert(first, cost(loan.a, loan.b, true));
    for (int i = 0; i <= limit; i++) {
      int hist[17] = {};
      while (!Q[i].empty()) {
        const State *s = Q[i].front();
        Q[i].pop_front();
        if (here.at(*s) < i)
          continue;
        hist[s->k]++;
        if (!dir)
          dates[s->k]++;
        assert(here.size() <= 10000000);
        auto add = [&](const State &t, int w) {
          assert(w >= 0 && w <= 2);
          if (dir && i + w > limit) {
            auto q = seen[0].find(t);
            if (q != seen[0].end() && q->second + i + w <= cap) {
              pairs++;
              if (pairs <= 30)
                cout << "match " << t.k << " " << q->second << " " << i << " "
                     << w << " " << t.m << endl;
              best = min(best, q->second + i + w);
            }
          }
          insert(t, i + w);
        };
        // All auxiliary inversions preserve the date. If this date
        // is absent from the prefix table, we only need arcs inside
        // the reverse budget. The zero-price fixed inverse stays.
        if (dir)
          reverse_step(*s, dates[s->k] ? 2 : r - i, add);
        else
          forward(*s, add);
      }
      cout << dir << " " << i << " " << here.size();
      for (auto t : hist)
        cout << " " << t;
      cout << endl;
    }
  }
  cout << "result " << best << " " << pairs << " " << seen[0].count(goal) << " "
       << seen[1].count(first) << endl;
}
} // namespace
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  assert(argc == 3);
  setup();
  assert(first.k == 2);
  int n;
  cin >> n;
  while (n--) {
    int a, b, w;
    cin >> a >> b >> w;
    assert(cin && a >= 0 && a < b && b < (1 << 22) && join(a, b) >= 0 &&
           (w == -1 || w == 1));
    auto record = fee.emplace(label(a, b), w);
    assert(record.second);
  }
  State terminal;
  terminal.k = 16;
  terminal.n = 31;
  for (int i = 0; i < 31; i++)
    cin >> terminal.v[i];
  assert(cin);

  scan(terminal, atoi(argv[1]), atoi(argv[2]));
}
