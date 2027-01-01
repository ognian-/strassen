// Simple cycles on the five-cube, conditioned on zero pair signature.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using W = uint32_t;
using List = array<W, 5>;
W bit(int v) { return W(1) << v; }
W axis[5];
int weight(W x) { return popcount(x) / 2; }
W derivative(W v) { return (v >> 16) ^ (v & 65535); }
vector<W> all[5];
map<W, vector<W>> finish;
int sig[5][5][5];
W signature(int i, W v) {
  W m = 0;
  for (int j = 0; j < 5; j++)
    if (j != i)
      for (int k = j + 1; k < 5; k++)
        if (k != i && popcount(v & axis[j] & axis[k]) % 4)
          m |= bit(sig[i][j][k]);
  return m;
}
#include "faces.h"
int main() {
  int n = 0;
  for (int i = 0; i < 5; i++) {
    for (int j = 0; j < 5; j++)
      if (j != i)
        for (int k = j + 1; k < 5; k++)
          if (k != i)
            sig[i][j][k] = sig[i][k][j] = n++;
    for (int v = 0; v < 32; v++)
      if ((v >> i) & 1)
        axis[i] |= bit(v);
  }
  for (int i = 0; i < 5; i++) {
    vector<W> base = {~W(0)};
    for (int j = 0; j < 5; j++)
      if (i != j) {
        base.push_back(axis[j]);
        for (int k = 0; k < j; k++)
          if (i != k)
            base.push_back(axis[k] & axis[j]);
      }
    for (int b = 1; b < 2048; b++) {
      W v = 0;
      for (int j = 0; j < 11; j++)
        if ((b >> j) & 1)
          v ^= base[j];
      all[i].push_back(v);
      if (i == 3)
        finish[derivative(v)].push_back(v);
    }
    sort(all[i].begin(), all[i].end(),
         [](W a, W b) { return weight(a) < weight(b); });
  }
  // Canonicalize only the first two directions. Every deletion here is a
  // literal cube symmetry.
  vector<array<int, 32>> perms;
  array<int, 5> p = {0, 1, 2, 3, 4};
  do {
    for (int t = 0; t < 32; t++) {
      array<int, 32> f;
      for (int v = 0; v < 32; v++) {
        int u = t;
        for (int i = 0; i < 5; i++)
          if (v & bit(i))
            u ^= bit(p[i]);
        f[v] = u;
      }
      perms.push_back(f);
    }
  } while (next_permutation(p.begin() + 2, p.end()));
  auto apply = [](W a, const auto &f) {
    W r = 0;
    while (a) {
      r |= bit(f[countr_zero(a)]);
      a &= a - 1;
    }
    return r;
  };
  map<W, List> witnesses;
  long long cycles = 0;
  for (auto a : all[0]) {
    int A = weight(a);
    if (A > 6)
      break;
    bool first = true;
    vector<int> stabilizer;
    for (int i = 0; i < int(perms.size()); i++) {
      W v = apply(a, perms[i]);
      if (v < a) {
        first = false;
        break;
      }
      if (v == a)
        stabilizer.push_back(i);
    }
    if (!first)
      continue;
    for (auto b : all[1]) {
      int B = weight(b);
      if (B < A)
        continue;
      if (A + 4 * B > 32)
        break;
      bool ok = true;
      for (int i : stabilizer)
        if (apply(b, perms[i]) < b) {
          ok = false;
          break;
        }
      if (!ok)
        continue;
      for (auto c : all[2]) {
        int C = weight(c);
        if (C < B)
          continue;
        if (A + B + 3 * C > 32)
          break;
        if (a & b & c)
          continue;
        auto it = finish.find(derivative(a ^ b ^ c));
        if (it == finish.end())
          continue;
        W doubles = (a & b) | (b & c) | (a & c);
        for (auto d : it->second) {
          if (d & doubles)
            continue;
          int D = weight(d);
          if (D < C || A + B + C + 2 * D > 32)
            continue;
          W e = a ^ b ^ c ^ d;
          if (weight(e) < D)
            continue;
          List edges = {a, b, c, d, e};
          W todo = a | b | c | d | e;
          int x = countr_zero(todo), prev = -1;
          while (todo & bit(x)) {
            todo ^= bit(x);
            int i = 0;
            while (i == prev || !(edges[i] & bit(x)))
              i++;
            prev = i;
            x ^= bit(i);
          }
          if (todo)
            continue;
          cycles++;
          W z = 0;
          for (int i = 0; i < 5; i++)
            z |= signature(i, edges[i]);
          assert(z);
          witnesses.try_emplace(z, edges);
        }
      }
    }
  }
  // Orbit closure uses adjacent permutations of the axes. Encode a triple by
  // 4 if all readings vanish, or by the unique vanishing axis (1,2,3).
  vector<int> ordered;
  for (auto &[key, v] : witnesses)
    ordered.push_back(key);
  set<int> seen(ordered.begin(), ordered.end());
  for (int it = 0; it < 10; it++) {
    auto start = ordered.size();
    for (int l = 0; l < 4; l++) {
      int table[30];
      auto exch = [l](int x) { return x == l ? l + 1 : x == l + 1 ? l : x; };
      for (int i = 0; i < 5; i++)
        for (int j = 0; j < 5; j++)
          for (int k = j + 1; k < 5; k++)
            if (i != j && i != k)
              table[sig[i][j][k]] = sig[exch(i)][exch(j)][exch(k)];
      for (size_t a = 0; a < ordered.size(); a++) {
        W r = ordered[a], x = 0;
        while (r) {
          x |= bit(table[countr_zero(r)]);
          r &= r - 1;
        }
        if (seen.insert(x).second)
          ordered.push_back(x);
      }
    }
    if (ordered.size() == start)
      break;
    assert(it < 9);
  }
  const int N = 9765625;
  vector<uint8_t> missed(N);
  for (W r : ordered) {
    int code = 0;
    for (int i = 0; i < 5; i++)
      for (int j = i + 1; j < 5; j++)
        for (int k = j + 1; k < 5; k++) {
          int x = !!(r & bit(sig[i][j][k])), y = !!(r & bit(sig[j][i][k])),
              z = !!(r & bit(sig[k][i][j]));
          assert((x + y + z) % 2 == 0);
          code = 5 * code + (!x && !y ? 4 : !x ? 1 : !y ? 2 : 3);
        }
    missed[code] = 1;
  }
  auto summarize = [&](auto &omitted) {
    for (int step = 1; step < N; step *= 5)
      for (int a = 0; a < N; a += step * 5)
        for (int b = a; b < a + step; b++) {
          for (int j = 1; j <= 3; j++) {
            omitted[b + step * j] |= omitted[b + 4 * step];
            omitted[b] |= omitted[b + step * j];
          }
        }
    long long bins[21] = {};
    int best = 100;
    int sample = -1;
    for (int a = 0; a < N; a++)
      if (!omitted[a]) {
        int s = 0;
        for (int u = a; u; u /= 5)
          s += (u % 5 != 0) + (u % 5 == 4);
        bins[s]++;
        if (s < best) {
          best = s;
          sample = a;
        }
      }
    cout << cycles << " " << witnesses.size() << " " << ordered.size() << " "
         << sample << " " << best << "\n";
    for (auto b : bins)
      cout << b << " ";
    cout << "\n";
  };
  summarize(missed);
  auto both = face_menus(ordered);
  summarize(both);
  for (auto &[key, v] : witnesses)
    if (popcount(key) == 6) {
      cout << key;
      for (W x : v)
        cout << " " << x;
      cout << "\n";
    }
}
