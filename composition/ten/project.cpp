// Covering a cut lets us extend independent internal points to a basis.
// Annihilate one of the two known factors of each, dropping the budget.
#define FANO_LIBRARY
#include "../nine/fano.cpp"
using Term = std::array<U, 3>;
using Tensor = std::vector<Term>;

struct Space {
  std::vector<Matrix> piv;
  Space(const Tensor &t, int i) {
    Matrix rows[9] = {};
    for (auto a : t) {
      Matrix m = outer(a[(i + 1) % 3], a[(i + 2) % 3]);
      for (U v = a[i]; v; v &= v - 1)
        rows[__builtin_ctz(v)] ^= m;
    }
    for (Matrix m : rows) {
      m = reduce(m, piv);
      if (m) {
        piv.push_back(m);
        std::sort(piv.rbegin(), piv.rend());
      }
    }
  }
  int rank() const { return piv.size(); }
  std::vector<Matrix> inside() const {
    Matrix w[512] = {};
    int n = 1;
    std::vector<Matrix> ans;
    for (auto p : piv) {
      for (int j = 0; j < n; j++) {
        Matrix u = w[j + n] = w[j] ^ p;
        if (one(u))
          ans.push_back(u);
      }
      n *= 2;
    }
    return ans;
  }
};

std::vector<U> active(const Space &s) {
  // Nonzero columns and their linear combinations, on the matrix row leg.
  Basis b;
  for (auto m : s.piv)
    for (int j = 0; j < 9; j++) {
      U v = 0;
      for (int i = 0; i < 9; i++)
        v |= U((m >> (9 * i + j)) & 1) << i;
      b.add(v);
    }
  std::vector<U> a = {0};
  for (auto x : b.pivot)
    if (x) {
      int n = a.size();
      for (int j = 0; j < n; j++)
        a.push_back(a[j] ^ x);
    }
  a.erase(a.begin());
  return a;
}

struct Workload {
  long long tests = 0, fano = 0, directions = 0;
};
bool possible(const Tensor &t, int budget, Workload &log) {
  log.tests++;
  Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
  int m = 0;
  for (int j = 1; j < 3; j++)
    if (s[j].rank() > s[m].rank())
      m = j;
  int r = s[m].rank(), slack = budget - r;
  if (slack < 0)
    return false;
  if (slack == 0) {
    Basis b;
    int n = 1;
    Matrix w[512] = {};
    for (auto p : s[m].piv) {
      for (int j = 0; j < n; j++)
        if (one(w[j + n] = w[j] ^ p))
          b.add(j + n);
      n *= 2;
    }
    return b.rank == r;
  }
  if (slack <= 2) {
    Cut c;
    Basis v;
    c.cache.resize(1 << r);
    for (int i = 0; i < r; i++) {
      v.add(1u << i);
      c.companion[i] = s[m].piv[i];
    }
    Work w;
    return !test(c, v, w, budget);
  }
  // Budget ten or less. Embed the active factor spaces in a 7 by 7 box.
  if (slack != 3 || r > 7)
    return true;
  auto x = active(s[m]), y = active(s[(m + 1) % 3]);
  assert(x.size() <= 127 && y.size() <= 127);
  // Retrieve independent coordinates from the active columns of both legs.
  auto coordinates = [](const std::vector<U> &a) {
    std::vector<int> ids;
    Basis b;
    for (int j = 0; j < 9; j++) {
      U col = 0;
      for (int i = 0; (1u << i) <= a.size(); i++)
        col |= ((a[(1 << i) - 1] >> j) & 1) << i;
      int old = b.rank;
      b.add(col);
      if (b.rank > old)
        ids.push_back(j);
    }
    assert((1u << b.rank) == a.size() + 1);
    return ids;
  };
  auto i = coordinates(x), j = coordinates(y);
  Span space, in;
  for (Matrix p : s[m].piv) {
    V v = 0;
    for (int a : i)
      for (int b : j)
        v = (v << 1) | U((p >> (9 * a + b)) & 1);
    space.add(v);
  }
  assert(space.n == r);
  Table table;
  for (U a = 1; a <= x.size(); a++)
    for (U b = 1; b <= y.size(); b++) {
      V v = 0;
      for (U h = a; h; h &= h - 1)
        v |= V(b) << (__builtin_ctz(h) * j.size());
      V q = v;
      for (int h = 0; h < r; h++)
        q = std::min(q, q ^ space.row[h]);
      if (q)
        table.insert(v, q);
      else
        in.add(v);
    }
  log.fano++;
  Stats st;
  return solve(table, in, budget, st);
}

Tensor project(Tensor t, int i, U x) {
  assert(x);
  for (auto &a : t)
    if (a[i] & (x & -x))
      a[i] ^= x;
  return t;
}
std::pair<U, U> factors(Matrix p) {
  assert(one(p));
  U x = 0, y = 0;
  for (int j = 0; j < 9; j++, p >>= 9)
    if (p & 511) {
      x |= 1u << j;
      y = p & 511;
    }
  return {x, y};
}
bool remove(const Tensor &t, int i, const std::vector<Matrix> &pts,
            Workload &log) {
  for (U mask = 0; mask < (1u << pts.size()); mask++) {
    Basis kill[3];
    for (int k = 0; k < int(pts.size()); k++) {
      auto [x, y] = factors(pts[k]);
      if (mask >> k & 1)
        kill[(i + 1) % 3].add(x);
      else
        kill[(i + 2) % 3].add(y);
    }
    Tensor u = t;
    for (auto &a : u)
      for (int j = 0; j < 3; j++)
        for (int h = 8; h >= 0; h--)
          if (a[j] >> h & 1)
            a[j] ^= kill[j].pivot[h];
    if (!possible(u, 11 - pts.size(), log))
      return false;
  }
  return true;
}
int classify(const Tensor &t, Workload &log) {
  Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
  for (int i = 0; i < 3; i++) {
    auto pts = s[i].inside();
    for (auto p : pts)
      if (!remove(t, i, {p}, log))
        return 1;
    for (int j = 0; j < int(pts.size()); j++)
      for (int k = 0; k < j; k++)
        if (!remove(t, i, {pts[j], pts[k]}, log))
          return 2;
  }
  // The remaining directions must span each full active leg.
  for (int i = 0; i < 3; i++) {
    auto choices = active(s[i]);
    Basis b;
    for (U v : choices) {
      log.directions++;
      if (possible(project(t, (i + 1) % 3, v), 10, log))
        b.add(v);
      if ((1u << b.rank) == choices.size() + 1)
        break;
    }
    if ((1u << b.rank) < choices.size() + 1)
      return 3;
  }
  return 0;
}
#ifndef PROJECT_LIBRARY
int main() {
  Term a[23];
  for (auto &row : a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  U mask;
  while (std::cin >> mask) {
    Tensor t;
    for (int j = 0; j < 23; j++)
      if (mask >> j & 1)
        t.push_back(a[j]);
    Workload log;
    int v = classify(t, log);
    std::cout << mask << " " << v << " " << log.tests << " " << log.fano << " "
              << log.directions << std::endl;
  }
}
#endif
