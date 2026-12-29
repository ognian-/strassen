// Finite constraint check on subsets of a 32-letter alphabet. The legal
// sets of assigned labels and the initial ordered tuples are data.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
using M = uint32_t;
using Seed = array<int, 4>;

struct Problem {
  M choices[1 << 15] = {};
  vector<Seed> initial;
  M all = 0;
};
struct Work {
  vector<M> prior[32];
  int seq[32], k = 4;
  M labels[32] = {};
  M full = 0;
  Work(M set, const vector<M> &rows) {
    vector<M> active;
    for (M row : rows) {
      M a = set & row;
      if (popcount(a) < 2)
        continue;
      assert(popcount(a) <= 4);
      bool sub = false;
      for (M b : active)
        if ((a & b) == a) {
          sub = true;
          break;
        }
      if (!sub)
        active.push_back(a);
    }
    assert(!active.empty());
    assert(popcount(active[0]) == 4);
    int score[32] = {};
    for (M row : active)
      for (M w = row; w; w &= w - 1)
        score[countr_zero(w)] += popcount(row);
    int peak = -1;
    for (M row : active)
      if (popcount(row) == 4) {
        int s = 0;
        for (M w = row; w; w &= w - 1)
          s += score[countr_zero(w)];
        if (s > peak) {
          peak = s;
          full = row;
        }
      }
    int i = 0;
    for (M w = full; w; w &= w - 1)
      seq[i++] = countr_zero(w);
    M picked = full;
    while (picked != set) {
      int high = -1, best = -1;
      for (M w = set ^ picked; w; w &= w - 1) {
        int j = countr_zero(w);
        M b = M(1) << j, seen = 0;
        for (M q : active)
          if (q & b)
            seen |= q;
        int s = 10000 * popcount(seen & picked) + score[j];
        if (s > high) {
          high = s;
          best = j;
        }
      }
      assert(best >= 0);
      seq[k++] = best;
      M b = M(1) << best;
      for (M q : active)
        if ((q & b) && (q & picked))
          prior[best].push_back(q & picked);
      picked |= b;
    }
  }
  bool extend(const Problem &p, int i) {
    if (i == k)
      return true;
    int j = seq[i];
    M cand = p.all;
    for (M q : prior[j]) {
      M mask = 0;
      for (M w = q; w; w &= w - 1)
        mask |= labels[countr_zero(w)];
      cand &= p.choices[mask];
      if (!cand)
        return false;
    }
    for (M w = cand; w; w &= w - 1) {
      labels[j] = w & -w;
      if (extend(p, i + 1))
        return true;
    }
    return false;
  }
  bool solve(const Problem &p) {
    for (auto &row : p.initial) {
      for (int i = 0; i < 4; i++)
        labels[seq[i]] = 1u << row[i];
      if (extend(p, 4))
        return true;
    }
    return false;
  }
};
int main() {
  int n, m, d;
  while (scanf("%d%d%d", &n, &m, &d) == 3) {
    vector<M> rows(n);
    for (M &t : rows)
      if (scanf("%u", &t) != 1)
        return 1;
    vector<Problem> ps(d);
    for (auto &p : ps) {
      int k, ok, begin;
      if (scanf("%d%d%d", &k, &ok, &begin) != 3)
        return 1;
      assert(0 < k && k <= 15);
      p.all = (1u << k) - 1;
      for (int i = 0; i < ok; i++) {
        M a;
        if (scanf("%u", &a) != 1)
          return 1;
        assert(a <= p.all);
        for (M s = a; s; s &= s - 1) {
          M b = s & -s;
          p.choices[a ^ b] |= b;
        }
      }
      for (int i = 0; i < begin; i++) {
        Seed x;
        for (int &v : x)
          if (scanf("%d", &v) != 1)
            return 1;
        p.initial.push_back(x);
      }
    }
    while (m--) {
      M set;
      if (scanf("%u", &set) != 1)
        return 1;
      Work tmp(set, rows);
      printf("%u", set);
      for (auto &p : ps) {
        if (tmp.solve(p)) {
          printf(" ");
          for (M w = set; w; w &= w - 1)
            printf("%x", countr_zero(tmp.labels[countr_zero(w)]));
        } else
          printf(" -");
      }
      printf("\n");
    }
  }
}
