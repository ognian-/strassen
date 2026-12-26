// Same graph and visibility as LIII. Indices of an unordered tree are
// canonical. Names control every DFS, ranked choice and physical spill tie.
#pragma once
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_census
#include "../fiftythree/walks.cpp"
#undef main
#pragma GCC diagnostic pop
#include <numeric>
using Labels = array<int, 67>;
Labels identity_names() {
  Labels names;
  iota(names.begin(), names.end(), 0);
  return names;
}
struct Trees {
  vector<Assign> axis[5];
  vector<int> out;
  Program g;
  Trees() {
    int l;
    cin >> l;
    out.resize(l);
    for (int &i : out)
      cin >> i;
    post(read());
    for (auto &R : axis) {
      int n;
      cin >> n;
      while (n--)
        R.push_back(read());
    }
    g.memory.reserve(8192);
  }
  void post(const Assign &v) {
    for (auto x : v) {
      g.a[x.j] = x.a;
      g.b[x.j] = x.b;
    }
  }
  void start(int m) {
    for (int i = 4; i >= 0; --i) {
      int n = int(axis[i].size());
      post(axis[i][m % n]);
      m /= n;
    }
    assert(cin && m == 0);
    g.prepare(out);
  }
};
struct Order {
  Labels name, orig;
  K changes = 0;
  explicit Order(Labels p) : name(p) {
    for (int i = 0; i < 67; i++) {
      orig[name[i]] = i;
      if (name[i] != i)
        changes |= bit(i);
    }
    for (int i = 0; i < 67; i++)
      assert(name[orig[i]] == i);
  }
  K by_name(K z) const {
    if (!(z & changes))
      return z;
    K w = z & ~changes;
    for (z &= changes; z; z &= z - 1)
      w |= bit(name[19 + countr_zero(z)]);
    return w;
  }
};
using Price = array<int, 3>;
Price prices(int h) { return {fee(h), max(h - 14, 0), max(h - 15, 0)}; }
Price operator+(Price x, const Price &y) {
  for (int j = 0; j < 3; j++)
    x[j] += y[j];
  return x;
}
constexpr Price infinity{999, 999, 999};
struct Entry {
  Price value;
  int gate;
};
struct Stop {};
struct Optimum {
  Program &g;
  int limit;
  int work = 0;
  unordered_map<K, Entry> table;
  Optimum(Program &G, int cap = 1000000000) : g(G), limit(cap) {}
  Price visit(Mark x) {
    if (!x.m)
      return {};
    if (auto pos = table.find(x.m); pos != table.end())
      return pos->second.value;
    K z = g.record(x).arcs;
    work += popcount(z);
    if (work > limit)
      throw Stop{};
    Price best = infinity;
    int winner = 0;
    Price step = prices(x.h), floor{};
    for (int h = x.h; h > 14; --h)
      floor = floor + prices(h);
    Option q[48];
    int n = 0;
    // A gate retiring both operands can be moved to the front of
    // any completion without increasing any cut's live count.
    for (; z; z &= z - 1) {
      int i = 19 + countr_zero(z);
      auto y = g.next(x, i);
      if (y.h < x.h) {
        q[0] = {i, y};
        n = 1;
        break;
      }
      q[n++] = {i, y};
    }
    if (n > 1)
      sort(q, q + n);
    for (int i = 0; i < n; ++i) {
      Price p = step + visit(q[i].v);
      if (p[0] < best[0])
        winner = q[i].i;
      for (int k = 0; k < 3; k++)
        best[k] = min(best[k], p[k]);
      if (best == floor)
        break;
    }
    table.emplace(x.m, Entry{best, winner});
    return best;
  }
};
struct Walk {
  Program &g;
  const Order &p;
  Mark x;
  array<int, 48> path{};
  Price charge{};
  int length = 0, work = 0, openWork = 0;
  bool paired = false;
  Walk(Program &G, const Order &P) : g(G), p(P), x(g.root) { ++g.epoch; }
  bool check(Mark u, int depth, int step = 0) {
    auto &r = g.record(u);
    K key = K(1) << depth;
    if (r.tried & key) {
      assert(!step);
      return r.yes & key;
    }
    r.tried |= key;
    if (!u.m || !depth) {
      r.yes |= key;
      return true;
    }
    K z = p.by_name(r.arcs);
    if (step) {
      work += popcount(z);
      if (step == 4) {
        for (K m = r.arcs; m; m &= m - 1) {
          int i = 19 + countr_zero(m);
          if (i >= 50) {
            assert(min(g.a[i], g.b[i]) == 37 && max(g.a[i], g.b[i]) == 41);
            paired = true;
          }
        }
      } else {
        int gate = step == 1 ? 31 : step == 2 ? 37 : 41;
        assert(z & bit(gate));
        z ^= bit(gate);
        if (check(g.next(u, gate), depth - 1, step + 1)) {
          r.yes |= key;
          return true;
        }
      }
    }
    for (; z; z &= z - 1) {
      if (!step)
        ++work;
      int i = p.orig[19 + countr_zero(z)];
      if (check(g.next(u, i), depth - 1)) {
        r.yes |= key;
        return true;
      }
    }
    return false;
  }
  void take(int i) {
    path[length++] = i;
    charge = charge + prices(x.h);
    x = g.next(x, i);
  }
  bool opening() {
    work += popcount(g.record(x).arcs);
    check(g.next(x, 24), 6, 1);
    int h = paired ? 19 : 39;
    bool ok = check(g.next(x, h), 6);
    openWork = work;
    if (ok)
      take(h);
    return ok;
  }
  bool advance(int depth) {
    Option q[48];
    int n = 0;
    for (K z = g.record(x).arcs; z; z &= z - 1) {
      int i = 19 + countr_zero(z);
      q[n++] = {p.name[i], g.next(x, i)};
    }
    work += n;
    sort(q, q + n);
    for (int i = 0; i < n; i++)
      if (check(q[i].v, depth)) {
        take(p.orig[q[i].i]);
        return true;
      }
    return false;
  }
  bool finish(int depth = 8) {
    while (x.m)
      if (!advance(depth))
        return false;
    assert(charge[0] == g.check(path));
    return true;
  }
};
