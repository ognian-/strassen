// Fast first pass: annihilate an independent set of products in one cut.
// When a pair is forced its two row factors span a known plane.
#define COVER_LIBRARY
#include "cover.cpp"

struct Survey {
  U a[23][3];
  Cut c[3];
  long long tests = 0, forced = 0;
  int ranks[3];
  Basis b[3];
  bool possible(U mask, int i, Basis kill, int budget, bool flip = false) {
    // Quotient factor i. Test the previous cut, whose column factors
    // are untouched and whose matrix rows use the projected leg.
    int j = (i + (flip ? 1 : 2)) % 3;
    Matrix row[9] = {};
    for (U t = mask; t; t &= t - 1) {
      auto x = a[__builtin_ctz(t)];
      U h = x[i];
      for (int d = 8; d >= 0; d--)
        if (h >> d & 1)
          h ^= kill.pivot[d];
      Matrix v = outer(h, x[3 - i - j]);
      for (U k = x[j]; k; k &= k - 1)
        row[__builtin_ctz(k)] ^= v;
    }
    Cut cut;
    Basis unit;
    Matrix piv[9];
    int n = 0;
    for (Matrix v : row) {
      for (int k = 0; k < n; k++)
        v = std::min(v, v ^ piv[k]);
      if (v) {
        if (++n > budget)
          return false;
        unit.add(1u << (n - 1));
        cut.companion[n - 1] = piv[n - 1] = v;
      }
    }
    if (n + 2 < budget)
      return true;
    tests++;
    cut.cache.resize(1 << n);
    if (n == budget) {
      Basis inside;
      for (int k = 1; k < (1 << n); k++)
        if (one(cut.matrix(k)))
          inside.add(k);
      return inside.rank == n;
    }
    Work work;
    return !test(cut, unit, work, budget);
  }
  bool quotient(Probe &q, U mask, U pair = 0, int bound = 12) {
    int k = &q.c - c;
    Basis left, right;
    auto add = [&](Matrix v) {
      U col[9] = {};
      for (int j = 0; v; v >>= 9, j++) {
        U row = v & 511;
        right.add(row);
        for (; row; row &= row - 1)
          col[__builtin_ctz(row)] |= 1u << j;
      }
      for (auto x : col)
        left.add(x);
    };
    for (U v : q.one_space.pivot)
      if (v)
        add(q.c.matrix(v));
    if (pair)
      add(q.c.matrix(pair));
    int a = (k + 1) % 3, b = (k + 2) % 3;
    int budget = bound - q.one_space.rank - (pair ? 2 : 0);
    return (ranks[a] + 2 < budget || possible(mask, b, right, budget)) &&
           (ranks[b] + 2 < budget || possible(mask, a, left, budget, true));
  }
  int process(U mask, int want) {
    int m = 0;
    for (int i = 0; i < 3; i++) {
      b[i] = c[i].basis(mask);
      ranks[i] = b[i].rank;
      m = std::max(m, ranks[i]);
    }
    if (m != want)
      return -1;
    // If W is cut k, kill its second factor (k+2), preserving (k+1).
    std::vector<Probe> qs;
    for (int pass = 0; pass < 2; pass++)
      for (int k = 0; k < 3; k++) {
        int i = (k + 2) % 3, j = (k + 1) % 3;
        if ((ranks[j] != m) != pass)
          continue;
        qs.emplace_back(c[k], b[k]);
        auto &q = qs.back();
        if (ranks[k] == 9 && q.two_space.rank < 5)
          return 1;
        if (!q.one_space.rank || ranks[j] + q.one_space.rank < 10)
          continue;
        if (!quotient(q, mask))
          return 3;
      }
    if (m < 9)
      return 0;
    auto it = std::min_element(qs.begin(), qs.end(), [](auto &a, auto &b) {
      if (a.b.rank != b.b.rank)
        return a.b.rank > b.b.rank;
      return a.key() < b.key();
    });
    if (it->one_space.rank >= 5)
      return 0;
    // For each possible collision project away the two right factors.
    {
      Basis survivors = it->one_space;
      for (U x : it->pairs) {
        forced++;
        if (quotient(*it, mask, x)) {
          survivors.add(x);
          if (survivors.rank >= 5)
            break;
        }
      }
      if (survivors.rank < 5)
        return 4;
    }
    return reason(*it);
  }
};

#ifndef FAST_LIBRARY
int main(int argc, char **argv) {
  Survey s;
  for (auto &row : s.a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  for (int j = 0; j < 3; j++)
    s.c[j].init(s.a, j);
  long long count[10] = {};
  auto check = [&](U mask) {
    int why = s.process(mask, std::stoi(argv[1]));
    if (why < 0)
      return;
    count[why]++;
    if (!why)
      std::cout << "open " << mask << "\n";
  };
  if (argc > 2) {
    U m;
    while (std::cin >> m)
      check(m);
  } else {
    for (U m = (1u << 13) - 1; m < (1u << 23);) {
      check(m);
      U x = m & -m, t = m + x;
      m = t | (((m ^ t) >> 2) / x);
    }
  }
  std::cout << "stats";
  for (auto v : count)
    std::cout << " " << v;
  std::cout << " " << s.tests << " " << s.forced << " " << probes << " "
            << planes << "\n";
}
#endif
