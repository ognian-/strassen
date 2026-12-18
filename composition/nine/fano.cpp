// Active seven-dimensional cuts with a budget of ten matrix points.
#define NINE_LIBRARY
#include "windows.cpp"
#include <array>
using V = uint64_t;
struct Span {
  V row[12] = {};
  int n = 0;
  void add(V x) {
    for (int j = 0; j < n; j++)
      x = std::min(x, x ^ row[j]);
    if (x)
      row[n++] = x;
  }
};
struct Point {
  V q, v;
  int next, gain;
};
struct Table {
  int hash[65536] = {};
  Point p[16384];
  int n = 0;
  int &lookup(V v) {
    U h = (v * 0x9e3779b97f4a7c15ULL) >> 48;
    while (hash[h] && p[hash[h]].q != v)
      h = (h + 1) & 65535;
    return hash[h];
  }
  void insert(V v, V q) {
    int &h = lookup(q);
    p[++n] = {q, v, h, 0};
    h = n;
  }
  void add(Span &s, int k) const {
    for (; k; k = p[k].next)
      s.add(p[k].v);
  }
};
struct Stats {
  long long planes = 0, triples = 0, ranks = 0, scans = 0;
};
bool solve(Table &t, Span in, int target, Stats &st) {
  int need = target - in.n;
  if (need <= 3)
    return true;
  std::vector<int> keys;
  for (int k = 1; k <= t.n; k++)
    if (t.p[k].q && t.lookup(t.p[k].q) == k) {
      Span s = in;
      t.add(s, k);
      t.p[k].gain = s.n - in.n;
      keys.push_back(k);
    }
  int m = keys.size();
  std::sort(keys.begin(), keys.end(), [&](int i, int j) {
    return std::pair(-t.p[i].gain, i) < std::pair(-t.p[j].gain, j);
  });
  int end = 0;
  while (end < m && t.p[keys[end]].gain > 1)
    ++end;
  // a,b are the first two occupied classes by decreasing gain.
  // With at most one productive key we still need a plane through a.
  for (int i = 0; i < m; i++) {
    auto a = t.p[keys[i]];
    if (a.gain == need - 2)
      return true;
    if (7 * a.gain < need)
      break;
    std::vector<int> paired;
    bool ready = false;
    auto list = [&]() -> const std::vector<int> & {
      if (!ready) {
        for (int l = std::max(end, i + 1); l < m; l++) {
          int h = t.lookup(t.p[keys[l]].q ^ a.q);
          if (h && t.p[h].gain == 1 && h > keys[l])
            paired.push_back(l);
        }
        st.scans += m - std::max(end, i + 1);
        ready = true;
      }
      return paired;
    };
    auto plane = [&](int j) -> bool {
      int ib = keys[j];
      auto b = t.p[ib];
      V ab = a.q ^ b.q;
      int h = t.lookup(ab);
      if (h && (t.p[h].gain > b.gain || (t.p[h].gain == b.gain && h < ib)))
        return false;
      if (a.gain + b.gain + (h ? t.p[h].gain : 0) + 4 * b.gain < need)
        return false;
      Span s = in;
      t.add(s, keys[i]);
      t.add(s, ib);
      t.add(s, h);
      st.planes++;
      if (s.n == target - 1)
        return true;
      if (s.n + 4 * b.gain < target)
        return false;
      // If another productive key is used outside, it can be chosen as c.
      auto finish = [&](int c) -> bool {
        V q = t.p[c].q;
        if (q == ab)
          return false;
        int d = t.lookup(q ^ a.q), e = t.lookup(q ^ b.q), f = t.lookup(q ^ ab);
        st.triples++;
        int upper = s.n + t.p[c].gain;
        for (int k : {d, e, f})
          if (k)
            upper += t.p[k].gain;
        if (upper < target)
          return false;
        st.ranks++;
        Span r = s;
        for (int k : {c, d, e, f})
          t.add(r, k);
        return r.n == target;
      };
      for (int l = j + 1; l < end; l++) {
        if (s.n + 4 * t.p[keys[l]].gain < target)
          break;
        if (finish(keys[l]))
          return true;
      }
      // Remaining outside keys each contribute at most one. Among three
      // of the four possible keys there must be a pair separated by a.
      if (s.n + 4 >= target) {
        if (s.n + 2 < target) {
          for (int l : list())
            if (l != j && finish(keys[l]))
              return true;
        } else {
          for (int l = std::max(i + 1, end); l < m; l++)
            if (l != j && finish(keys[l]))
              return true;
        }
      }
      return false;
    };
    for (int j = i + 1; j < end; j++)
      if (plane(j))
        return true;
    // If b is a singleton, four or more required singleton keys force
    // some pair along a. Pick that pair as b,a+b (ties are immaterial).
    if (a.gain + 6 >= need) {
      if (need - a.gain >= 4) {
        for (int j : list())
          if (plane(j))
            return true;
      } else {
        for (int j = std::max(i + 1, end); j < m; j++)
          if (plane(j))
            return true;
      }
    }
  }
  return false;
}

#ifndef FANO_LIBRARY
int main() {
  U a[23][3];
  for (auto &row : a)
    for (auto &v : row)
      std::cin >> v;
  Cut cuts[3];
  for (int i = 0; i < 3; i++)
    cuts[i].init(a, i);
  U mask;
  while (std::cin >> mask) {
    Basis b[3];
    std::vector<int> cols[3];
    int best = -1, u = 10;
    for (int j = 0; j < 3; j++) {
      for (int k = 0; k < 9; k++) {
        int before = b[j].rank;
        b[j].add(cuts[j].slot[k] & mask);
        if (b[j].rank > before)
          cols[j].push_back(k);
      }
      assert(b[j].rank <= 7);
      if (b[j].rank != 7)
        continue;
      Basis in;
      U w[128] = {};
      int n = 1;
      for (auto v : b[j].pivot)
        if (v) {
          for (int i = 0; i < n; i++) {
            w[i + n] = w[i] ^ v;
            if (cuts[j].rank(w[i + n]) == 1)
              in.add(w[i + n]);
          }
          n *= 2;
        }
      if (in.rank < u) {
        u = in.rank;
        best = j;
      }
    }
    assert(best >= 0 && u <= 3);
    auto &x = cols[(best + 1) % 3], &y = cols[(best + 2) % 3];
    Span w;
    for (U v : b[best].pivot)
      if (v) {
        Matrix m = cuts[best].matrix(v);
        V t = 0;
        for (int i : x)
          for (int j : y)
            t = (t << 1) | U((m >> (9 * i + j)) & 1);
        w.add(t);
      }
    assert(w.n == 7);
    // Enumerate all active outer products, using the same coordinate
    // order for projecting to the quotient and testing the rank.
    Table t;
    Span in;
    for (int i = 1; i < (1 << x.size()); i++)
      for (int j = 1; j < (1 << y.size()); j++) {
        V v = 0;
        for (unsigned k = 0; k < x.size(); k++)
          if (i >> k & 1)
            v |= V(j) << (k * y.size());
        V q = v;
        for (int k = 0; k < w.n; k++)
          q = std::min(q, q ^ w.row[k]);
        if (q)
          t.insert(v, q);
        else
          in.add(v);
      }
    assert(in.n == u);
    Stats st;
    bool yes = solve(t, in, 10, st);
    std::cout << mask << " " << best << " " << u << " " << st.planes << " "
              << st.triples << " " << st.ranks << " " << st.scans << " " << yes
              << std::endl;
  }
}
#endif
