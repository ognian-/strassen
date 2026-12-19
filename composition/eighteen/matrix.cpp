// Second projections at budget eleven. Index the planes through each
// three- or four-dimensional column space before catalogue construction.
#define XII_LIBRARY
#include "../twelve/project.cpp"
#include <set>
using Item = std::pair<U, Matrix>;
using List = std::vector<Item>;
Matrix trans(Matrix w) {
  Matrix u = 0;
  for (int i = 0; w; w >>= 9, ++i)
    u |= outer(w & 511, 1u << i);
  return u;
}
void merge18(Basis &b, const Basis &a) {
  for (U v : a.pivot)
    if (v)
      b.add(v);
}
struct Totals {
  long long attempts = 0, screened = 0, directions = 0, fast = 0,
            extensions = 0, bypass = 0, full = 0, internal = 0;
};
struct Index {
  std::vector<Matrix> rows;
  List low, triples, entering[512], more[512];
  Basis ones, twos;
  bool drop[512] = {};
  Index(const Space &s, bool flip) {
    Matrix span[256] = {};
    for (auto m : s.piv) {
      Matrix p = flip ? trans(m) : m;
      int n = 1 << rows.size();
      rows.push_back(p);
      for (int i = 0; i < n; i++) {
        U j = n + i;
        auto w = span[j] = span[i] ^ p;
        int k = mrank(w);
        if (k <= 2) {
          twos.add(j);
          if (k == 1) {
            ones.add(j);
            drop[factors(w).first] = true;
          } else
            low.push_back({j, w});
        } else if (k <= 4) {
          if (k == 3)
            triples.push_back({j, w});
          Basis a;
          for (auto v = trans(w); v; v >>= 9)
            a.add(v & 511);
          U points[16] = {};
          int q = 1;
          for (U x : a.pivot)
            if (x) {
              for (int u = 0; u < q; u++) {
                U v = points[q + u] = x ^ points[u];
                (k == 3 ? entering : more)[v].push_back({j, w});
              }
              q *= 2;
            }
        }
      }
    }
    assert(rows.size() == 8);
  }
  bool allows(U v, Totals &stat) {
    auto project1 = [&](Matrix y) {
      return y ^ outer(v, (y >> (9 * __builtin_ctz(v))) & 511);
    };
    if (drop[v])
      return true;
    Basis two = twos;
    for (auto [j, w] : entering[v])
      two.add(j);
    if (two.rank < 4) {
      stat.fast++;
      return false;
    }
    Basis in = ones;
    for (auto [j, w] : low)
      if (one(project1(w)))
        in.add(j);
    if (in.rank >= 4) {
      stat.bypass++;
      return true;
    }
    std::vector<Matrix> piv;
    for (auto x : rows) {
      Matrix u = reduce(project1(x), piv);
      assert(u);
      piv.push_back(u);
      std::sort(piv.rbegin(), piv.rend());
    }
    std::map<Matrix, Family> f;
    for (auto a : {&low, &entering[v]})
      for (auto [j, w] : *a)
        if (outside(in, j))
          catalogue(project1(w), j, piv, f, in);
    using It = decltype(f.begin());
    std::vector<It> order;
    for (auto it = f.begin(); it != f.end(); ++it)
      order.push_back(it);
    std::stable_sort(order.begin(), order.end(), [](auto a, auto b) {
      return a->second.differences.rank > b->second.differences.rank;
    });
    Basis pool = in;
    int last = -1;
    for (int j = int(order.size()) - 1; j >= 0; j--) {
      merge18(pool, order[j]->second.differences);
      if (pool.rank >= 4) {
        last = j;
        break;
      }
    }
    Cut cut;
    Basis co;
    for (int i = 0; i < 9; i++) {
      co.add(1u << i);
      if (i < 8)
        cut.companion[i] = piv[i];
    }
    for (int j = 0; j <= last; j++) {
      Matrix pt = order[j]->second.point;
      Basis lo = two;
      for (auto a : {&triples, &more[v]})
        for (auto [i, w] : *a)
          if (lo.rank < 7 && outside(lo, i) && mrank(project1(w) ^ pt) == 2)
            lo.add(i);
      if (lo.rank < 7)
        continue;
      stat.extensions++;
      if (cut.cache.empty())
        cut.cache.resize(512);
      cut.companion[8] = pt;
      std::fill(cut.cache.begin() + 256, cut.cache.end(), 0);
      Work work;
      if (!test(cut, co, work, 11))
        return true;
    }
    return false;
  }
};
// Rank-eight first quotient, same-leg second projections. Use either
// untouched cut if its full rank survives. A failure on one suffices.
struct Check {
  Totals stat;
  std::map<std::array<U, 3>, bool> cache;
  Results run;
  Check() { run.host = 0; }
  bool next(const Tensor &t, int i, U u) {
    stat.attempts++;
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    for (int k = 0; k < 3; k++)
      for (auto p : s[k].inside()) {
        auto [x, y] = factors(p);
        stat.internal++;
        if (!run.screen(project(t, (k + 1) % 3, x), 11) ||
            !run.screen(project(t, (k + 2) % 3, y), 11))
          return false;
      }
    int a = (i + 2) % 3, b = (i + 1) % 3;
    auto candidates = active(s[a]);
    if (s[a].rank() == 8 || s[b].rank() == 8) {
      std::vector<Index> tests;
      tests.reserve(2);
      if (s[a].rank() == 8)
        tests.emplace_back(s[a], false);
      if (s[b].rank() == 8)
        tests.emplace_back(s[b], true);
      Basis accepted;
      for (auto v : candidates)
        if (outside(accepted, v)) {
          stat.directions++;
          std::array<U, 3> key = {U(i), std::min({u, v, u ^ v}),
                                  std::max({u, v, u ^ v})};
          auto [it, init] = cache.emplace(key, true);
          if (init) {
            stat.screened++;
            for (auto &test : tests)
              if (!test.allows(v, stat)) {
                it->second = false;
                break;
              }
          }
          if (it->second)
            accepted.add(v);
          if ((1u << accepted.rank) == 1 + candidates.size())
            break;
        }
      if ((1u << accepted.rank) != 1 + candidates.size())
        return false;
    }
    stat.full++;
    for (int k = 0; k < 3; k++) {
      int leg = (a + k) % 3;
      if (!run.spans(t, 12, s[leg], leg))
        return false;
    }
    return true;
  }
  int check(const Tensor &t, int r) {
    if (r == 9) {
      Two q;
      int n = 0;
      int why = q.test(t, n);
      stat.attempts = q.second;
      stat.directions = q.run.directions;
      stat.internal = n;
      return why;
    }
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    for (int k = 0; k < 3; k++)
      for (auto p : s[k].inside()) {
        auto [x, y] = factors(p);
        for (auto [i, u] :
             {std::pair<int, U>{(k + 1) % 3, x}, {(k + 2) % 3, y}})
          if (!next(project(t, i, u), i, u))
            return 2;
      }
    for (int k = 0; k < 3; k++) {
      int i = (k + 1) % 3;
      Basis accepted;
      auto choices = active(s[k]);
      for (U u : choices)
        if (outside(accepted, u)) {
          if (next(project(t, i, u), i, u))
            accepted.add(u);
          if ((1u << accepted.rank) == 1 + choices.size())
            break;
        }
      if ((1u << accepted.rank) != 1 + choices.size())
        return 4;
    }
    return 0;
  }
};
#ifndef XVIII_LIBRARY
int main() {
  Term a[23];
  for (auto &row : a)
    for (auto &u : row)
      std::cin >> u;
  U m;
  while (std::cin >> m) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    int r = 0;
    for (int i = 0; i < 3; i++)
      r = std::max(r, Space(t, i).rank());
    Check q;
    int reason = q.check(t, r);
    auto s = q.stat;
    std::cout << m << " " << r << " " << reason << " " << s.attempts << " "
              << s.directions << " " << s.screened << " " << s.fast << " "
              << s.extensions << " " << s.bypass << " " << s.full << " "
              << s.internal << std::endl;
  }
}
#endif
