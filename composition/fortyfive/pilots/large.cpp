// Extend the two truncated traversals. Each state is the sorted list
// of packed 9-bit triples. Zero denotes unused space after a merge.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <iostream>
#include <unordered_set>
using namespace std;
using List = array<unsigned, 14>;
struct Hash {
  size_t operator()(List const &v) const {
    size_t h = 0;
    for (auto z : v)
      h = (h ^ (z * 0x9e3779b97f4a7c15ull)) * 0x100000001b3ull;
    return h;
  }
};
using W = __uint128_t;
unsigned read(unsigned x, int k) { return (x >> (9 * k)) & 511; }
W outer(unsigned z) {
  W w = 0;
  for (unsigned x = read(z, 1); x; x &= x - 1)
    w |= W(read(z, 2)) << (9 * countr_zero(x));
  return w;
}
struct Basis {
  W table[81] = {};
  W reduce(W w, bool add = false) {
    while (w) {
      int i = w >> 64 ? 127 - countl_zero(uint64_t(w >> 64))
                      : 63 - countl_zero(uint64_t(w));
      if (!table[i]) {
        if (add)
          table[i] = w;
        break;
      }
      w ^= table[i];
    }
    return w;
  }
};
int main() {
  int i, v;
  while (cin >> i >> v) {
    List start;
    W goal = 0;
    auto term = [&]() {
      unsigned a, b, c;
      cin >> a >> b >> c;
      assert(a && b && c && max({a, b, c}) <= 511);
      unsigned z = a | (b << 9) | (c << 18);
      if (a & (v & -v)) {
        goal ^= outer(z);
        z ^= v;
      }
      return z;
    };
    for (auto &z : start) {
      z = term();
      assert(read(z, 0));
    }
    auto last = term();
    assert(!read(last, 0));
    sort(start.begin(), start.end());
    unordered_set<List, Hash> seen;
    deque<List> q;
    auto add = [&](List w) {
      sort(w.begin(), w.end());
      if (seen.insert(w).second)
        q.push_back(w);
    };
    add(start);
    long long moves = 0, hit = 0, merges = 0;
    unordered_set<unsigned> pairs;
    Basis all;

    long long shorter = 0, success = 0;
    int min_terms = 14;
    List witness{};
    unsigned lifted = 0;
    while (!q.empty() && seen.size() <= 12000000) {
      List z = q.front();
#ifdef EXPORT_STATES
      assert(fwrite(z.data(), sizeof(unsigned), 14, stdout) == 14);
#endif
      q.pop_front();
      for (auto t : z)
        if (t && pairs.insert(t >> 9).second) {
          all.reduce(outer(t), true);
        }
      if (!all.reduce(goal)) {
        Basis local;
        for (auto t : z)
          if (t)
            local.reduce(outer(t), true);
        if (!local.reduce(goal))
          hit++;
      }
      if (!z[0]) {
        ++shorter;
#ifndef EXPORT_STATES
        cout << "short " << i;
        for (auto t : z)
          if (t)
            cout << " " << t;
        cout << "\n";
#endif
        W mat[14];
        unsigned n = 0;
        for (unsigned t : z)
          if (t)
            mat[n++] = outer(t);
        min_terms = min(min_terms, int(n));
        W M = goal;
        for (unsigned l = 0; l < (1u << n); l++) {
          if (l)
            M ^= mat[countr_zero(l)];
          W rem = M;
          int rank = 0;
          while (rem && rank <= 14 - int(n)) {
            unsigned d = 0;
            while (!(rem & 511))
              rem >>= 9;
            d = unsigned(rem) & 511u;
            W pivot = d & -d;
            W next = 0;
            for (int col = 0; rem; col++, rem >>= 9) {
              W a = rem & 511;
              if (a & pivot)
                a ^= d;
              next |= a << (9 * col);
            }
            rank++;
            rem = next;
          }
          if (rank <= 14 - int(n)) {
            if (!success) {
              witness = z;
              lifted = l ^ (l >> 1);
            }
            success++;
            break;
          }
        }
      }
      for (int j = 0; j < 14; j++)
        if (z[j])
          for (int k = j + 1; k < 14; k++) {
            unsigned a = z[j], b = z[k], x = a ^ b;
            int count = 0, s = 0;
            for (int u = 0; u < 3; u++)
              if (!read(x, u)) {
                count++;
                s = u;
              }
            if (!count)
              continue;
            if (count > 1) {
              List w = z;
              w[k] = 0;
              w[j] = 0;
              if (x)
                for (int u = 0; u < 3; u++)
                  if (read(x, u))
                    w[j] = a ^ (read(b, u) << (9 * u));
              add(w);
              merges++;
              moves++;
              continue;
            }
            for (int t = 1; t <= 2; t++) {
              List w = z;
              w[j] ^= b & (511u << (9 * ((s + t) % 3)));
              w[k] ^= a & (511u << (9 * ((s + 3 - t) % 3)));
              add(w);
              moves++;
            }
          }
    }
#ifdef EXPORT_STATES
    assert(q.empty() && !hit);
#else
    cout << i << " " << seen.size() << " " << moves << " " << merges << " "
         << q.size() << " " << hit << " " << pairs.size() << " "
         << bool(all.reduce(goal)) << " " << shorter << " " << min_terms << " "
         << success << " " << lifted;
    if (success)
      for (unsigned t : witness)
        cout << " " << t;
    cout << endl;
#endif
  }
}
