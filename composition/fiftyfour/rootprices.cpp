// Exact minimax decision trees and nonadaptive panels on a finite class.
// Each line of output is for one input class after any side information.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numeric>
#include <tuple>
#include <unordered_map>
#include <vector>

using namespace std;
using mask = uint32_t;
using label = uint16_t;
using ids = vector<int>;
using record = array<label, 32>;
using branches = vector<ids>;

template <class F> void each(mask m, F f) {
  for (; m; m &= m - 1)
    f(countr_zero(m));
}

mask bits(int q) { return q == 32 ? ~0u : (1u << q) - 1; }
mask diff(const record &a, const record &b, int width) {
  mask z = 0;
  for (int i = 0; i < width; ++i)
    z |= (mask(a[i] != b[i]) << i);
  return z;
}

struct bounds {
  int lo = 1, hi = 33, q = -1;
};

struct Solver {
  int n, width;
  bool cyclic;
  vector<record> A;
  unordered_map<uint64_t, bounds> history;
  mask cover = 0;
  int fixed = 0;
  int leaves[33] = {}, used[32] = {};

  Solver(int n0, int m, bool c) : n(n0), width(m), cyclic(c) {}
  void read(int t) {
    A.resize(t);
    for (auto &a : A) {
      if (fread(a.data(), sizeof(label), width, stdin) != size_t(width))
        abort();
    }
    sort(A.begin(), A.end());
    A.erase(unique(A.begin(), A.end()), A.end());
  }

  // In each branch a chosen row is still unhit. Consider all its columns.
  void hit(const vector<mask> &rows, mask bought, int budget, mask banned) {
    if (budget >= fixed)
      return;
    mask active = 0, first = 0;
    int bound = budget;
    for (mask z : rows)
      if (!(z & bought)) {
        z &= ~banned;
        if (!z)
          return;
        if (!first || popcount(z) < popcount(first))
          first = z;
        if (!(active & z)) {
          active |= z;
          if (++bound >= fixed)
            return;
        }
      }
    if (!first) {
      fixed = budget;
      cover = bought;
      return;
    }
    each(first, [&](int i) {
      hit(rows, bought | (1u << i), budget + 1, banned);
      banned |= 1u << i;
    });
  }

  void separate() {
    if (A.size() == 1)
      return;
    int t = A.size();
    fixed = width;
    cover = bits(width);
    if (width <= 16 && t >= 70) {
      vector<bool> fail(1 << width);
      for (int i = 0; i < t; ++i)
        for (int j = 0; j < i; ++j)
          fail[bits(width) ^ diff(A[i], A[j], width)] = true;
      for (int k = 0; k < width; ++k)
        for (mask z = 0; z <= bits(width); ++z)
          if (fail[z])
            fail[z & ~(1u << k)] = true;
      for (mask z = 0; z <= bits(width); ++z)
        if (!fail[z] && popcount(z) < fixed) {
          fixed = popcount(z);
          cover = z;
        }
    } else {
      vector<mask> rows;
      for (int i = 0; i < t; ++i) {
        if (cyclic && t >= 70) {
          // The universe contains every shift. A single representative of
          // the first orbit suffices if all rotated obligations are kept.
          bool skip = false;
          for (int k = 1; k < n && !skip; ++k) {
            record alt = A[i];
            for (int j = 0; j < width; ++j)
              alt[j] = A[i][j / n * n + (j + k) % n];
            if (alt < A[i])
              skip = true;
          }
          if (skip)
            continue;
        }
        for (int j = 0; j < (cyclic && t >= 70 ? t : i); ++j)
          if (i != j) {
            mask z = diff(A[i], A[j], width);
            assert(z);
            rows.push_back(z);
          }
      }
      sort(rows.begin(), rows.end());
      rows.erase(unique(rows.begin(), rows.end()), rows.end());
      if (cyclic && t >= 70) {
        assert(width == 2 * n);
        auto r = move(rows);
        rows.clear();
        // Thin the potentially long list before restoring full symmetry.
        sort(r.begin(), r.end(),
             [](mask a, mask b) { return popcount(a) < popcount(b); });
        for (mask z : r) {
          bool redundant = false;
          for (mask h : rows)
            if ((h & z) == h) {
              redundant = true;
              break;
            }
          if (redundant)
            continue;
          for (int k = 0; k < n; ++k) {
            rows.push_back(z);
            mask low = 1u | (1u << n);
            z = ((z << 1) & bits(width) & ~low) | ((z >> (n - 1)) & low);
          }
        }
      }
      sort(rows.begin(), rows.end(), [](mask a, mask b) {
        return pair(popcount(a), a) < pair(popcount(b), b);
      });
      vector<mask> keep;
      for (mask z : rows) {
        bool discard = false;
        for (mask r : keep)
          if ((z & r) == r) {
            discard = true;
            break;
          }
        if (!discard)
          keep.push_back(z);
      }
      hit(keep, 0u, 0, 0u);
    }
    // Retest the selected panel without symmetries.
    vector<record> check(t);
    for (int i = 0; i < t; ++i)
      each(cover, [&](int j) { check[i][j] = A[i][j]; });
    sort(check.begin(), check.end());
    assert(unique(check.begin(), check.end()) == check.end());
    assert(popcount(cover) == fixed);
  }

  mask varying(const ids &S) {
    mask z = 0;
    for (int i : S)
      z |= diff(A[S[0]], A[i], width);
    return z;
  }
  uint64_t key(const ids &S, mask z) { return uint64_t(S[0]) << 32 | z; }

  branches classify(const ids &S, int q) {
    map<label, ids> P;
    for (int x : S)
      P[A[x][q]].push_back(x);
    branches C;
    for (auto &r : P)
      if (r.second.size() > 1)
        C.emplace_back(move(r.second));
    stable_sort(C.begin(), C.end(),
                [](const ids &a, const ids &b) { return a.size() > b.size(); });
    return C;
  }
  bool possible(const ids &S, int d, bool root = false, bool force = false) {
    if (S.size() == 1)
      return true;
    if (d == 0)
      return false;
    mask z = varying(S);
    auto &p = history[key(S, z)];
    if (p.lo > d)
      return false;
    if (p.hi <= d)
      return true;
    int m = S.size();
    if (!force && min(m - 1, popcount(z & cover)) <= d)
      return true;
    mask tryset = z;
    if (cyclic && root) {
      tryset = 1;
      if (width > n)
        tryset |= 1u << n;
      tryset &= z;
    }
    vector<tuple<int, int, int>> options;
    // The largest product of d alphabet sizes is an upper bound on
    // the number of leaves below this state.
    int alph[32] = {};
    static int counts[65536] = {};
    each(tryset, [&](int j) {
      int worst = 0, collision = 0;
      for (int x : S) {
        int &a = counts[A[x][j]];
        alph[j] += (!a);
        collision += a;
        worst = max(worst, ++a);
      }
      for (int x : S)
        counts[A[x][j]] = 0;
      options.emplace_back(worst, collision, j);
    });
    if (!root || !cyclic) {
      sort(alph, alph + width, greater<int>());
      auto total = 1;
      for (int j = 0; j < min(width, d) && total < m; ++j)
        total *= alph[j];
      if (total < m) {
        p.lo = d + 1;
        return false;
      }
    }
    sort(options.begin(), options.end());
    for (auto [worst, collision, j] : options) {
      if (d == 1 && worst > 1)
        break;
      bool ok = true;
      for (const auto &c : classify(S, j))
        if (!possible(c, d - 1)) {
          ok = false;
          break;
        }
      if (ok) {
        p.hi = d;
        p.q = j;
        return true;
      }
    }
    p.lo = d + 1;
    return false;
  }

  int audit(const ids &S, int d) {
    if (S.size() == 1) {
      leaves[d]++;
      return d;
    }
    assert(possible(S, d, false, true));
    int j = history.at(key(S, varying(S))).q;
    assert(j >= 0);
    used[j]++;
    map<label, ids> P;
    for (int x : S)
      P[A[x][j]].push_back(x);
    assert(P.size() > 1);
    int depth = d;
    for (auto &child : P)
      depth = min(depth, audit(child.second, d - 1));
    return depth;
  }
  void solve() {
    separate();
    ids S(A.size());
    iota(S.begin(), S.end(), 0);
    int d = fixed;
    if (d) {
      while (d > 1 && possible(S, d - 1, true))
        d--;
      assert(possible(S, d, true, true));
    }
    int q = d ? history.at(key(S, varying(S))).q : -1;
    assert(audit(S, d) == 0 &&
           accumulate(leaves, leaves + d + 1, 0) == int(A.size()));
    printf("%zu %d %u %d %d %zu %d %d", A.size(), fixed, cover, d, q,
           history.size(), accumulate(used, used + n, 0),
           accumulate(used + n, used + width, 0));
    for (int i = d; i >= 0; --i)
      printf(" %d", leaves[i]);
    putchar('\n');
  }
};

int main() {
  uint32_t fields[4];
  while (fread(fields, 4, 4, stdin) == 4) {
    Solver s(fields[0], fields[1], fields[2]);
    s.read(fields[3]);
    s.solve();
  }
  return 0;
}
