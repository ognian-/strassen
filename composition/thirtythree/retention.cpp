// Delayed actions. Release is allowed before each read, and reacquisition
// costs a fee if a cold count uses the live coefficient.
#include "base_marks.hpp"
struct Plan {
  int price = 999, mask = -1;
};
struct Game {
  Solver g[4];
  unordered_map<Key, Plan, Hash> memo;
  unordered_map<Key, int, Hash> fails;
  int overlap = 0, charge, slots = 2, rent;
  Plan play(Set s, int stage, int d, int used, int resets, int warm, int cap,
            vector<int> *trace = nullptr, int cert = 0) {
    auto &p = g[stage];
    if (stage == 2 && (g[3].done(s) || p.done(s))) {
      if (trace)
        trace->push_back(-2);
      int a = play(s, 0, d, used, resets, warm, cap, trace, cert).price;
      int b = play(s, 1, d, used, resets, warm, cap, trace, cert).price;
      return {max(a, b), -2};
    }
    if (stage != 2 && p.done(s)) {
      if (trace)
        trace->push_back(0);
      return {0, 0};
    }
    if (!d || cap <= 0)
      return {};
    int live = 0;
    for (Set v = s; v; v.pop())
      live |= p.obs[v.first()] ^ p.obs[s.first()];
#ifndef PAID_TAGS
    if (resets >= d)
      used = 0, resets = d - 1;
    used &= live | (p.digit >> 1);
#endif
    Key key{s, (cert << 24) | (stage << 22) | (int(warm) << 20) | (d << 15) |
                   (resets << 12) | used};
    auto q = memo.find(key);
    if (!trace && q != memo.end())
      return q->second;
    if (!trace && fails.count(key) && fails[key] >= cap)
      return {};
    Plan best;
    auto inspect = [&](int mask, int next, vector<int> *w) {
      auto &a = p.queries[p.inv[mask]];
      int need = (mask & p.digit ? 1 : 0) |
                 (slots == 2 && (mask & (p.digit >> 1)) ? 2 : 0);
      if (next & ~(need | warm))
        return;
      if (need && !next)
        return; // slot billed during the current read
      int price = a.n + (next != 0) + bool(need & ~warm) * charge +
                  ((need & ~warm) == 3 ? overlap : 0) + (next == 3 ? rent : 0);
#ifdef PAID_TAGS
      if (used & mask)
        price += __builtin_popcount((need | next) & warm & ~cert);
#endif
      int cost = price;
      if (w)
        w->push_back(4 * mask + next);
      if (cost >= best.price || cost > cap)
        return;
      bool reset = used & mask;
      for (auto &piece : a.groups)
        if (Set u = s & piece; u) {
#ifdef RESIDUAL_BOUND
          // An unresolved successor needs an observation. Compulsory
          // prefetch also requires at least one warm slot on that read.
#ifdef REQUIRE_PREFETCH
          constexpr int residual = 2;
#else
          constexpr int residual = 1;
#endif
          if (!trace && !p.done(u) && (stage != 2 || !g[3].done(u)) &&
              (d == 1 || price + residual > min(cap, best.price - 1)))
            return;
#endif
          if (u == s)
            return;
          int v = play(u, stage, d - 1, reset ? mask : used | mask,
                       resets - reset, next, min(cap, best.price - 1) - price, w
#ifdef EXTEND_TAGS
                       ,
#ifdef TWO_RESETS
                       (reset ? ((warm&~cert&next)*5 | ((cert>>2)&next)) :
                                cert&(next*5))
#else
                       (reset ? (warm & ~cert) : cert) & next
#endif
#endif
                       )
                      .price;
          cost = max(cost, v + price);
          if (cost >= best.price || cost > cap)
            return;
        }
      best = {cost, 4 * mask + next};
    };
    if (trace) {
      assert(q != memo.end());
      int m = q->second.mask;
      inspect(m / 4, m % 4, trace);
      assert(best.price <= cap);
      return best;
    }
    for (const auto &a : p.queries) {
      if (a.n > cap || a.n >= best.price)
        break;
      if ((a.mask & ~live & ~(p.digit >> 1)) || (!resets && (a.mask & used)))
        continue;
#ifdef REQUIRE_PREFETCH
      if (!(a.mask & (p.digit >> 1)))
        continue;
      if (cap < a.n + 1)
        continue;
#endif
      for (int slot = 0; slot <= (rent < 0 ? 2 : 3); slot++)
        inspect(a.mask, slot, nullptr);
    }
    if (best.price <= cap)
      memo.emplace(key, best);
    else
      fails[key] = cap;
    return best;
  }
};
int main() {
  int n;
  cin >> n;
  for (int i = 0; i < n; ++i) {
    Game t;
    for (auto &p : t.g)
      p.read();
    int d;
    int f, cap;
    int resets = 2;
#ifdef LONG_GAME
    cin >> resets;
#endif
    cin >> d >> f >> cap;
#ifdef PAID_TAGS
    cap+=4;
#endif
    for (int rent : {-1, 0}) {
      t.overlap = (f + 1) / 2;
      t.memo.clear();
      t.fails.clear();
      t.charge = f;
      t.rent = rent;
#ifdef EXTEND_TAGS
      int bound;
      cin >> bound;
      auto r = t.play(t.g[0].init, 2, d, 0, resets, true, bound);
      if (r.price > bound) {
        cout << "-1 0" << endl;
        continue;
      }
#else
      auto r = t.play(t.g[0].init, 2, d, 0, resets, true, cap + 2 * f);
      assert(r.price <= cap + 2 * f);
#endif
      vector<int> w;
      t.play(t.g[0].init, 2, d, 0, resets, true, r.price, &w);
      cout << r.price << " " << w.size();
      for (auto m : w)
        cout << " " << m;
      cout << endl;
    }
  }
}
