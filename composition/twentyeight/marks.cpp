// Previous query partitions and final-attachment intersection oracle.
#include "base_marks.hpp"
using Layer = Solver::Layer;
constexpr int PRE = 2;
constexpr int IMP = 1000;
struct Decision {
  int fee = IMP, ask = -1;
};
struct Deadline {
  Solver game[4];
  unordered_map<Key, Decision, Hash> table;
  unordered_map<Key, int, Hash> failed;
  unordered_map<Key, int, Hash> lower;
  int L, digit;
  long calls = 0;
  void read() {
    for (int p = 0; p < 4; p++) {
      auto &x = game[p];
      x.read();
      assert(x.obs == game[0].obs && x.digit == game[0].digit);
      if (p < 3)
        x.clash();
    }
    L = game[0].L;
    digit = game[0].digit;
    assert(L <= 10);
  }
  // Unbounded depth with no holding fee. Singleton refinement costs
  // the same and any earlier answer can be retained once obtained.
  int solo(Set s, int p, int forbidden) {
    if (p < PRE)
      return game[p].solo(s, forbidden).fee;
    if (game[3].done(s))
      return max(solo(s, 0, forbidden), solo(s, 1, forbidden));
    Key key{s, forbidden};
    auto it = lower.find(key);
    if (it != lower.end())
      return it->second;
    auto &g = game[p];
    int best = IMP;
    for (int i = 0; i < L; i++) {
      int b = 1 << i;
      if (forbidden & b || g.inv[b] < 0)
        continue;
      auto &q = g.queries[g.inv[b]];
      Set u = s & q.groups[0], v = s & q.groups[1];
      if (!u || !v)
        continue;
      best = min(best, 1 + max(solo(u, p, forbidden), solo(v, p, forbidden)));
    }
    return lower.emplace(key, best).first->second;
  }
  // mode 0 free, 1 held through the next query, 2 irrevocably released.
  Decision solve(Set s, int phase, int mode, int used, int d, int r,
                 int cap = 999) {
    auto &g = game[phase];
    if (phase == PRE && game[3].done(s)) {
      int a = solve(s, 0, mode, used, d, r, cap).fee;
      if (a > cap)
        return {};
      int b = solve(s, 1, mode, used, d, r, cap).fee;
      if (b > cap)
        return {};
      return {max(a, b), -2};
    }
    if (g.done(s))
      return {0, 0};
    if (!d || cap <= 0)
      return {};
    if (r >= d)
      used = 0, r = d - 1;
    int live = 0, v = g.obs[s.first()];
    for (Set x = s; x; x.pop())
      live |= v ^ g.obs[x.first()];
    used &= live;
    if (mode == 1 && !(live & digit)) {
      int a = solve(s, phase, 2, used, d, r, cap).fee;
      if (a <= cap)
        return {a, -3};
      return {};
    }
    int ban = (r ? 0 : used) | (mode == 2 ? digit : 0);
    if (d == 1) {
      auto q = g.single(s, ban);
      if (q.ask < 0)
        return {};
      if (mode == 1) {
        auto b = g.single(s, ban | digit);
        if (b.fee <= q.fee + 1)
          return {b.fee, -3};
        return {q.fee + 1, q.ask};
      }
      return {q.fee, q.ask};
    }
    int code = (phase << 23) | (mode << 20) | (d << 14) | (r << 11) | used;
    Key key{s, code};
    auto it = table.find(key);
    if (it != table.end())
      return it->second;
    auto miss = failed.find(key);
    if (miss != failed.end() && miss->second >= cap)
      return {};
    Decision best;
    int stop = 0;
    if (cap >= d) {
      stop = solo(s, phase, ban);
      if (stop > cap)
        return {};
      if (mode == 1) {
        int alt = solo(s, phase, ban | digit);
        if (alt == stop && stop <= d)
          return {stop, -3};
        stop = min(alt, stop + 1);
        if (stop > cap)
          return {};
      }
    }
    if (mode == 1 && !(ban & digit)) {
      auto z = solve(s, phase, 2, used, d, r, cap);
      if (z.fee <= cap) {
        best = {z.fee, -3};
        if (best.fee == stop)
          return table.emplace(key, best).first->second;
      }
    } else if (mode == 1) {
      auto z = solve(s, phase, 2, used, d, r, cap);
      return z.fee <= cap ? Decision{z.fee, -3} : Decision{};
    }
    for (auto &q : g.queries) {
      int c = q.n + (mode == 1);
      if (c > cap || c >= best.fee)
        break;
      if (q.mask & (ban | ~live))
        continue;
      calls++;
      Set large{};
      array<Set, 12> child;
      int n = 0;
      bool ok = true;
      for (auto t : q.groups) {
        auto v = s & t;
        if (v == s) {
          ok = false;
          break;
        }
        if (!v || g.done(v))
          continue;
        if (large.count() < v.count())
          swap(large, v);
        if (v)
          child[n++] = v;
      }
      if (!ok)
        continue;
      int next = min(best.fee - 1, cap) - c;
      bool reset = used & q.mask;
      int touched = reset ? q.mask : used | q.mask;
      if (large)
        child[n++] = large;
      int value = c;
      while (n) {
        int a =
            solve(child[--n], phase, mode, touched, d - 1, r - reset, next).fee;
        if (a > next) {
          ok = false;
          break;
        }
        value = max(value, c + a);
      }
      if (ok) {
        best = {value, q.mask};
        if (value == stop)
          break;
      }
    }
    if (best.fee < IMP)
      return table.emplace(key, best).first->second;
    failed[key] = cap;
    return {};
  }
  void trace(Set s, int phase, int mode, int used, int d, int r,
             vector<int> &word, int cap) {
    auto z = solve(s, phase, mode, used, d, r, cap);
    assert(z.ask != -1 && z.fee <= cap);
    word.push_back(z.ask);
    if (!z.ask)
      return;
    if (z.ask == -2) {
      for (int p = 0; p < 2; p++)
        trace(s, p, mode, used, d, r, word, cap);
      return;
    }
    if (z.ask == -3) {
      trace(s, phase, 2, used, d, r, word, cap);
      return;
    }
    auto &g = game[phase];
    auto &q = g.queries[g.inv[z.ask]];
    bool reset = used & z.ask;
    assert(r >= reset);
    for (auto t : q.groups)
      if (auto v = s & t)
        trace(v, phase, mode, reset ? q.mask : used | q.mask, d - 1, r - reset,
              word, cap - q.n - (mode == 1));
  }
  void panel(int phase, int mode) {
    int bound = 999;
    auto init = game[0].init;
    int floor = solo(init, phase, 0);
    if (mode)
      floor = min(floor + 1, solo(init, phase, digit));
    assert(floor <= L + 1);
    cout << floor << " ";
    for (int d = 1; d <= L + 1; d++) {
      auto h = solve(init, phase, mode, 0, d, 2, bound);
      assert(h.fee >= floor);
      vector<int> w;
      if (h.fee < IMP) {
        bound = h.fee;
        trace(init, phase, mode, 0, d, 2, w, bound);
      }
      bool stop = h.fee == floor || h.fee <= d;
      cout << h.fee << " " << w.size() << " ";
      for (int i : w)
        cout << i << " ";
      cout << int(stop) << " ";
      if (stop)
        return;
    }
    assert(false);
  }
  void run() {
    panel(PRE, 0);
    panel(0, 1);
    panel(1, 1);
    panel(PRE, 1);
    cout << calls << " " << table.size() << " " << failed.size() << "\n"
         << flush;
  }
};
int main() {
  int n;
  cin >> n;
  for (int t = 0; t < n; t++) {
    Deadline s;
    s.read();
    s.run();
  }
}
