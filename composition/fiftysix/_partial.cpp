// LVI. Independent minimax values. An endpoint bit is forced when every
// minimizing policy admits a maximizing path ending in that outage orbit.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
using K = uint64_t;
using Stock = array<int, 3>;
const int BAD = 100000;
struct V {
  int m = 0, n = 0, p = 0, M = 0, N = 0;
};
V inf{BAD, BAD, BAD, 0, 0};
int wt(int z) { return popcount((unsigned)z); }
V pay(V a, int hit, int mark) {
  if (a.m == BAD)
    return inf;
  a.m += wt(hit);
  a.n += wt(hit & ~mark);
  a.p = max(a.p, wt(hit));
  return a;
}
V low(V a, V b) {
  return {min(a.m, b.m), min(a.n, b.n), min(a.p, b.p),
          a.m == b.m  ? (a.M & b.M)
          : a.m < b.m ? a.M
                      : b.M,
          a.n == b.n  ? (a.N & b.N)
          : a.n < b.n ? a.N
                      : b.N};
}
V high(V a, V b) {
  return {max(a.m, b.m), max(a.n, b.n), max(a.p, b.p),
          a.m == b.m  ? (a.M | b.M)
          : a.m > b.m ? a.M
                      : b.M,
          a.n == b.n  ? (a.N | b.N)
          : a.n > b.n ? a.N
                      : b.N};
}
struct Plan {
  // k 0 done, 1 separate after first, 2/3 separate/disclose initially,
  // 4 known second in X, 5 both tagged initially (reachable prefixes).
  int k = 0, c = 0, j = -1, b = -1;
  int idx() const { return (((k * 2 + c) * 5 + j + 1) * 64 + b + 1); }
  int end() const {
    return k == 2 || k == 3 ? 0 : k == 1 || j < 0 ? 1 + c : 3 + 4 * c + j;
  }
};
struct Loc {
  int p = 0, x = 0, y = 0;
  Loc shift(int u) const { return {2 * p & u, 2 * x & u, 2 * y & u}; }
  int diff(Loc L) const { return (p ^ L.p) | (x ^ L.x) | (y ^ L.y); }
  int id(int h) const { return (((p << h) | x) << h) | y; }
};
struct Game {
  int n, h, guard;
  string word;
  Stock initial;
  vector<int> mask, A;
  unordered_map<K, V> states, tails;
  map<pair<int, int>, vector<Loc>> places;
  Stock shape(Plan g, int &X, int &Y) {
    auto r = initial;
    int c = g.c, j = g.j;
    X = Y = 3;
    if (g.k == 2 || g.k == 3) {
      X = 2;
      return r;
    }
    r[2]--;
    if (g.k == 1) {
      X = c;
      Y = 2;
      return r;
    }
    r[2]++; // absorb protected wait
    if (j >= 0 && j < 3)
      r[j]--;
    if (g.k == 5) {
      X = 2;
      if (j >= 0 && j < 3)
        Y = j;
      return r;
    }
    if (j != 3)
      r[c]++;
    if (g.k == 4)
      X = j == 3 ? c : j;
    return r;
  }
  vector<Loc> &legal(int t, Plan g) {
    auto [it, ok] = places.try_emplace({t, Plan{g.k, g.c, g.j}.idx()});
    auto &list = it->second;
    if (ok) {
      int x, y;
      auto r = shape(g, x, y);
      const int role[4] = {A[t], mask[t] ^ A[t], mask[t], 0};
      for (int p = 0; p <= mask[t]; p++) {
        if (wt(p & A[t]) > r[0] || wt(p & ~A[t]) > r[1])
          continue;
        int a = role[x] & ~p;
        for (;;) {
          int l = a & -a;
          int b = role[y] & ~(p | l);
          for (;;) {
            int u = b & -b;
            if (wt(mask[t] ^ (p | l | u)) <= r[2])
              list.push_back({p, l, u});
            if (!b)
              break;
            b -= u;
          }
          if (!a)
            break;
          a -= l;
        }
      }
    }
    return list;
  }
  K key(int t, Plan g, Loc z, int mark) {
    return (K(g.idx() * 64 + t) << (4 * h)) | (z.id(h) << h) | mark;
  }
  V future(int t, Plan g, Loc z, int mark) {
    if (t + 1 == n)
      return {0, 0, 0, 1 << g.end(), 1 << g.end()};
    int u = mask[t + 1];
    return choose(t + 1, g, z.shift(u), 2 * mark & u, false, 0);
  }
  struct Det {
    int m = BAD, p = BAD;
    array<unsigned char, 64> N;
  };
  unordered_map<K, Det> all;
  // After disclosure, every continuation reaches the same terminal category.
  // Compute all input name marks together. Only the name column depends on
  // them.
  Det &deterministic(int t, Plan g, Loc z, bool repair, int forced) {
    auto k = (key(t, g, z, 0) << (h + 1)) | (repair << h) | forced;
    auto [it, new_] = all.try_emplace(k);
    Det &best = it->second;
    if (!new_)
      return best;
    best.N.fill(255);
    for (auto l : legal(t, g)) {
      int hit = (z.diff(l) & (repair ? ~0 : ~1)) | forced;
      bool now = !repair && g.k == 4 && t == g.b;
      Det *d = nullptr;
      int shift = 0, u = mask[t];
      if (now)
        d = &deterministic(t, {0, g.c, g.j}, {l.p}, true, l.x);
      else if (t + 1 < n) {
        u = mask[t + 1];
        shift = 1;
        d = &deterministic(t + 1, g, l.shift(u), false, 0);
      }
      if (d && d->m == BAD)
        continue;
      int moved = wt(hit);
      best.m = min(best.m, moved + (d ? d->m : 0));
      best.p = min(best.p, max(moved, d ? d->p : 0));
      for (int mark = 0; mark <= mask[t]; mark += 1 + !repair) {
        int charge = wt(hit & ~mark);
        int next = d ? d->N[((mark | hit) << shift) & u] : 0;
        best.N[mark] = min<int>(best.N[mark], charge + next);
      }
    }
    return best;
  }
  V choose(int t, Plan g, Loc z, int mark, bool repair, int forced) {
    if (!guard && (g.k == 0 || g.k == 4)) {
      auto &d = deterministic(t, g, z, repair, forced);
      if (d.m == BAD)
        return inf;
      return {d.m, d.N[mark], d.p, 1 << g.end(), 1 << g.end()};
    }
    auto k = (key(t, g, z, mark) << (h + 1)) | (repair << h) | forced;
    if (auto i = states.find(k); i != states.end())
      return i->second;
    V best = inf;
    for (auto l : legal(t, g)) {
      int hit = (z.diff(l) & (repair ? ~0 : ~1)) | forced;
      if (hit && !repair && (guard || g.k == 2 || g.k == 3))
        continue;
      int M = mark | hit;
      V cont = repair ? future(t, g, l, M) : phase(t, g, l, M);
      best = low(best, pay(cont, hit, mark));
    }
    states[k] = best;
    return best;
  }
  // The same collapsed assignment when the future calendar becomes known.
  V tell(int t, int c, int j, int b, Loc z, int mark, int killed) {
    // z.x is the damaged incumbent, z.y the future loss, wait absorbed.
    Plan g = {b < 0 ? 0 : 4, c, j, b};
    if (j == 3)
      z.y = z.x;
    else if (z.x & (c == 0 ? A[t] : ~A[t]))
      z.p |= z.x;
    z.x = z.y;
    z.y = 0;
    return choose(t, g, z, mark, true, killed);
  }
  vector<pair<int, int>> targets(int t, Loc z) {
    vector<pair<int, int>> out;
    Stock used = {z.p & A[t], z.p & ~A[t], mask[t] ^ (z.p | z.x | z.y)};
    for (int j = 0; j < 3; j++) {
      int u = used[j];
      if (wt(u) < initial[j] - (j == 2))
        out.emplace_back(j, 0);
      for (; u; u &= u - 1)
        out.emplace_back(j, u & -u);
    }
    out.emplace_back(3, z.x);
    return out;
  }
  V phase(int t, Plan g, Loc z, int mark) {
    if (!g.k)
      return future(t, g, z, mark);
    if (g.k == 4) {
      if (t < g.b)
        return future(t, g, z, mark);
      assert(t == g.b);
      return choose(t, {0, g.c, g.j}, {z.p}, mark, true, z.x);
    }
    K k = key(t, g, z, mark);
    if (auto it = tails.find(k); it != tails.end())
      return it->second;
    V worst = future(t, g, z, mark);
    if (g.k == 1) {
      for (auto [j, l] : targets(t, z)) {
        int p = (z.p & ~l) | (j == 3 ? 0 : z.x);
        worst = high(worst, choose(t, {0, g.c, j}, {p}, mark, true, l));
      }
    } else {
      int F = mask[t] ^ (z.p | z.x);
      for (int c = 0; c < 2; c++) {
        vector<int> L;
        if (wt(F) < initial[2])
          L.push_back(0);
        for (int p = F; p; p &= p - 1)
          L.push_back(p & -p);
        for (int l : L) {
          int forced = l & (c == 0 ? ~A[t] : A[t]);
          Loc a = {z.p, l, z.x};
          if (g.k == 2)
            worst = high(worst, choose(t, {1, c}, a, mark, true, forced));
          else {
            worst = high(worst, tell(t, c, -1, -1, {a.p, l}, mark, forced));
            for (auto [j, y] : targets(t, a))
              for (int b = t + 1; b < n; b++)
                worst = high(worst,
                             tell(t, c, j, b, {a.p & ~y, l, y}, mark, forced));
          }
        }
      }
    }
    tails[k] = worst;
    return worst;
  }
  void print(V v) {
    if (v.m == BAD)
      v = {-1, -1, -1, 0, 0};
    cout << v.m << " " << v.n << " " << v.p << " " << v.M << " " << v.N << " ";
  }
  V known(int c, int j) {
    Plan plan{5, c, j};
    V answer;
    vector<int> prev{0};
    for (int t = 0; t < n; t++) {
      vector<int> next;
      vector<Loc> here;
      for (Loc a : legal(t, plan)) {
        int u = Loc{a.p & ~1, a.x & ~1, a.y & ~1}.id(h);
        if (!binary_search(prev.begin(), prev.end(), u))
          continue;
        here.push_back(a);
        if (t + 1 < n)
          next.push_back(a.shift(mask[t + 1]).id(h));
      }
      sort(next.begin(), next.end());
      prev.swap(next);
      for (int b = j < 0 ? -1 : t + 1; b < (j < 0 ? 0 : n); b++) {
        V best = inf;
        for (Loc a : here)
          best =
              low(best, tell(t, c, j, b, a, 0, a.x & (c == 0 ? ~A[t] : A[t])));
        answer = high(answer, best);
      }
    }
    return answer;
  }
  void run() {
    n = word.size();
    assert(n < 64 && h <= 6 && initial[2]);
    int u = 0, v = 0;
    for (char x : word) {
      if (x == 'a' || x == 'b')
        u = v = 0;
      u = (2 * u + 1) & ((1 << h) - 1);
      v = (2 * v + (x == 'A' || x == 'a')) & u;
      mask.push_back(u);
      A.push_back(v);
    }
    for (guard = 1; guard >= 0; guard--) {
      print(choose(0, {2}, {}, 0, false, 0));
      if (!guard) {
        print(choose(0, {3}, {}, 0, false, 0));
        for (int c = 0; c < 2; c++)
          for (int j = -1; j < 4; j++) {
            if ((j >= 0 && j < 3 && initial[j] <= (j == 2)) ||
                (j >= 0 && n < 2))
              print(inf);
            else
              print(known(c, j));
          }
      }
      states.clear();
      tails.clear();
    }
    cout << '\n' << flush;
  }
};
int main() {
  Game g;
  while (cin >> g.word >> g.h >> g.initial[0] >> g.initial[1] >> g.initial[2]) {
    g.run();
    g = Game{};
  }
}
