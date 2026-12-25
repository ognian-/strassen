// Delayed first reset, height 18, one-reset certificates. Minimize
// exception count globally for each permitted total number of marks.
#include "base_marks.hpp"

namespace {
constexpr int N = 7, INF = 1 << 20;
struct Scores {
  int v[N];
  Scores(int x = INF) { fill(v, v + N, x); }
  int &operator[](int q) { return v[q]; }
  bool valid() const { return v[N - 1] < INF; }
};
Scores combine(Scores a, Scores b) {
  Scores s;
  for (int k = 0; k < N; k++)
    for (int j = 0; j <= k; j++)
      s[k] = min(s[k], a[j] + b[k - j]);
  return s;
}
struct Node {
  int stage, d, used, warm, cert, due, cap;
  Set S;
};
struct Step {
  int code, paid, marks;
  vector<Node> child;
};

struct Game {
  Solver G[4];
  unordered_map<Key, Scores, Hash> seen;
  int mode = 0, fee = 0, scale = 1;

  // For a last question, the cheapest retention is precisely need.
  // Precompute the successful masks per (state set, disclosure stage).
  // Pair contradictions reject some masks. Every survivor is tested on
  // the complete intersections, including both choices after disclosure.
  struct Range {
    int floor = INF;
    vector<int> masks;
  };
  unordered_map<Key, Range, Hash> one;
  bool terminal(Set s, int i) {
    if (i != 2)
      return G[i].done(s);
    return (G[3].done(s) || G[2].done(s)) && G[0].done(s) && G[1].done(s);
  }
  int livebits(Set s, int i) {
    int l = 0;
    for (Set t = s; t; t.pop())
      l |= G[i].obs[t.first()] ^ G[i].obs[s.first()];
    return l | (G[i].digit >> 1);
  }
  const Range &last(Set s, int i) {
    Key key{s, i};
    if (auto p = one.find(key); p != one.end())
      return p->second;
    auto &z = one[key];
    auto &g = G[i];
    int forbid = 1023 ^ livebits(s, i);
    auto allowed = g.free[forbid];
    for (int k = i < 2 ? i : 0; k <= (i < 2 ? i : 1); k++) {
      for (Set t = s; t; t.pop())
        for (auto &b : G[k].conflicts[t.first()]) {
          Set r;
          r.add(b.y);
          if (!r.in(s))
            continue;
          u any = 0;
          for (int p = 0; p < 16; p++)
            any |= allowed.x[p] &= b.available.x[p];
          if (!any)
            return z;
        }
    }
    for (int j = 0; j < 16; j++)
      for (u m = allowed.x[j]; m; m &= m - 1) {
        int b = 64 * j + countr_zero(m);
        auto &a = g.queries[b];
        bool ok = true;
        for (Set p : a.groups)
          if (Set t = s & p; t && !terminal(t, i)) {
            ok = false;
            break;
          }
        if (ok) {
          z.masks.push_back(b);
          z.floor = min(z.floor,
                        a.n + int(bool(a.mask & (g.digit | (g.digit >> 1)))));
        }
      }
    return z;
  }
  int floor(Set s, int i) {
    if (i == 2 && (G[3].done(s) || G[2].done(s)))
      return max(floor(s, 0), floor(s, 1));
    if (i != 2 && G[i].done(s))
      return 0;
    return last(s, i).floor;
  }
  Scores final_read(Node h) {
    auto &[i, d, used, warm, cert, due, cap, s] = h;
    auto &g = G[i];
    const auto &range = last(s, i);
    if (range.floor * scale > cap)
      return {};
    Scores best;
    for (int z : range.masks) {
      auto &a = g.queries[z];
      if (a.n * scale > cap)
        break;
      int x = a.mask;
      int need = ((x & g.digit) ? 1 : 0) | ((x & (g.digit >> 1)) ? 2 : 0);
      bool waive = (due == 1 && !(need & 2));
      if (waive && !(mode & 2))
        continue;
      int q = (used & x) ? popcount(unsigned(need & warm & ~cert)) : 0;
      int bill =
          scale * (a.n + bool(need) + popcount(unsigned(need & ~warm)) + q) +
          fee * waive;
      if (bill > cap)
        continue;
      for (int j = q; j < N; j++)
        best[j] = min(best[j], int(waive));
      if (best[0] == 0)
        break;
    }
    return best;
  }

  // Questions with two turns left can be filtered independent of the
  // thermal state by the last-turn floors of all their answer sets.
  struct Deck {
    int end = 0;
    vector<int> list;
  };
  unordered_map<Key, Deck, Hash> two;
  const vector<int> &penultimate(Set s, int i, int live, int cap) {
    auto &g = G[i];
    Deck &a = two[Key{s, i}];
    for (; a.end < int(g.queries.size()); a.end++) {
      auto &q = g.queries[a.end];
      if (q.n > cap)
        break;
      int base = q.n + bool(q.mask & (g.digit | (g.digit >> 1)));
      if (q.mask & ~live)
        continue;
      Set side[12];
      int n = 0;
      for (auto z : q.groups)
        if (Set u = s & z; u) {
          if (!n || side[0].count() >= u.count())
            side[n++] = u;
          else {
            side[n++] = side[0];
            side[0] = u;
          }
        }
      if (n < 2)
        continue;
      int bound = 0;
      for (int j = 0; j < n; j++) {
        bound = max(bound, floor(side[j], i));
        if (base + bound > 18)
          break;
      }
      if (base + bound <= 18)
        a.list.push_back(a.end + (bound << 10));
    }
    return a.list;
  }

  bool finish(Node h) { return h.stage != 2 && G[h.stage].done(h.S); }
  template <class F> void options(Node h, F accept) {
    auto &[i, d, used, warm, cert, due, cap, s] = h;
    auto &g = G[i];
    if (i == 2 && (G[3].done(s) || G[2].done(s))) {
      Node u = h, v = h;
      u.stage = 0;
      v.stage = 1;
      accept(Step{-2, 0, 0, {u, v}});
      return;
    }
    if (!d || cap <= 0)
      return;
    int live = livebits(s, i);
    const vector<int> *Q =
        (d == 2 ? &penultimate(s, i, live, cap / scale) : nullptr);
    int size = Q ? Q->size() : g.queries.size();
    for (int j = 0; j < size; j++) {
      int packed = Q ? (*Q)[j] : j, residual = packed >> 10;
      auto &a = g.queries[packed & 1023];
      if (a.n * scale > cap)
        break;
      if ((a.n + residual) * scale > cap)
        continue;
      int x = a.mask;
      bool reset = used & x;
      if ((d >= 3 && reset) || (x & ~live & ~(g.digit >> 1)))
        continue;
      int need = ((x & g.digit) ? 1 : 0) | ((x & (g.digit >> 1)) ? 2 : 0);
      bool waive = (due == d && !(need & 2));
      if (waive && !(mode & 2))
        continue;
      int owed = max(0, due - int(bool(need & 2) || waive));
      vector<Set> branch;
      for (auto z : a.groups)
        if (Set u = s & z; u)
          branch.push_back(u);
      if (branch.size() < 2)
        continue;
      int toll = scale * (a.n + bool(need) + popcount(unsigned(need & ~warm))) +
                 fee * waive;
      if (toll + residual * scale > cap)
        continue;
      for (int keep = 0; keep < 4; keep++) {
        bool drop = need && !keep;
        int pre = keep & ~(warm | need);
        if ((drop && !(mode & 1)) || (pre && !(mode & 4)))
          continue;
        int charge = drop + waive + popcount(unsigned(pre));
        int q = reset ? popcount(unsigned((need | keep) & warm & ~cert)) : 0;
        int bill = scale * (a.n + bool(need | keep) +
                            popcount(unsigned((need | keep) & ~warm)) + q) +
                   fee * charge;
        if (bill + residual * scale > cap)
          continue;
        int next = (reset ? (warm & ~cert) : cert) & keep;
        Step t{4 * x + keep, charge, q, {}};
        for (auto u : branch)
          t.child.push_back({i, d - 1, reset ? x : used | x, keep, next, owed,
                             cap - bill, u});
        if (accept(t))
          return;
      }
    }
  }
  Scores price(Node h) {
    if (finish(h))
      return Scores(0);
    if (h.stage == 2 && (G[3].done(h.S) || G[2].done(h.S))) {
      Node a = h, b = h;
      a.stage = 0;
      b.stage = 1;
      Scores q = price(a);
      return q.valid() ? combine(q, price(b)) : q;
    }
    if (h.d == 0 || h.cap <= 0)
      return {};
    if (h.d == 1)
      return final_read(h);
    Key k{h.S, h.used | (h.d << 10) | (h.stage << 13) | (h.warm << 15) |
                   (h.cert << 17) | (h.due << 19) | (h.cap << 21)};
    if (auto q = seen.find(k); q != seen.end())
      return q->second;
    Scores best;
    options(h, [&](const Step &t) {
      if (best[6] <= t.paid && best[t.marks] <= t.paid)
        return false;
      Scores cost(t.paid);
      for (auto u : t.child) {
        Scores reply = price(u);
        if (!reply.valid())
          return false;
        cost = combine(cost, reply);
        if (!cost.valid())
          return false;
      }
      for (int q = t.marks; q < N; q++)
        best[q] = min(best[q], cost[q - t.marks]);
      return best[0] == 0;
    });
    seen.emplace(k, best);
    return best;
  }
  void show(Node h, int space, vector<int> &word) {
    if (finish(h)) {
      word.push_back(0);
      return;
    }
    int opt = price(h)[space];
    assert(opt < INF);
    bool matched = false;
    options(h, [&](const Step &t) {
      if (t.marks > space || t.paid > opt)
        return false;
      vector<Scores> pref(1, Scores(t.paid));
      for (auto c : t.child) {
        Scores s = price(c);
        if (!s.valid())
          return false;
        pref.push_back(combine(pref.back(), s));
      }
      int q = space - t.marks;
      if (pref.back()[q] != opt)
        return false;
      vector<int> budget(t.child.size());
      for (int i = int(t.child.size()) - 1; i >= 0; i--) {
        Scores s = price(t.child[i]);
        int p = 0;
        while (p <= q && pref[i][q - p] + s[p] != pref[i + 1][q])
          p++;
        assert(p <= q);
        budget[i] = p;
        q -= p;
      }
      word.push_back(t.code);
      for (int i = 0; i < int(budget.size()); i++)
        show(t.child[i], budget[i], word);
      matched = true;
      return true;
    });
    assert(matched);
  }
};
} // namespace
int main() {
  int n;
  cin >> n;
  assert(n == 1);
  Game t;
  for (auto &g : t.G) {
    g.read();
    assert(g.L == 10);
  }
  int cap;
  for (auto &g : t.G) {
    assert(g.obs == t.G[0].obs && g.queries.size() == t.G[0].queries.size());
    for (int j = 0; j < int(g.queries.size()); j++)
      assert(g.queries[j].mask == t.G[0].queries[j].mask);
    g.clash();
  }
  while (cin >> t.mode >> t.fee >> t.scale) {
    assert(0 <= t.fee && t.scale > 0 && t.scale <= 12);
    cap = 18 * t.scale;
    t.seen.clear();
    Node h{2, 4, 0, 1, 0, 3, cap, t.G[0].init};
    auto w = t.price(h);
    for (int q = 0; q < 7; q++) {
      cout << t.mode << " " << t.fee << " " << t.scale << " " << q << " "
           << (w[q] == INF ? -1 : w[q]);
      if (w[q] != INF && (q == 0 || w[q - 1] != w[q])) {
        vector<int> seq;
        t.show(h, q, seq);
        for (auto a : seq)
          cout << " " << a;
      }
      cout << "\n";
    }
    cout.flush();
  }
}
