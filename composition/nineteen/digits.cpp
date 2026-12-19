// Unit elimination modulo eight. Divide the even residual rows at each level.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <thread>
#include <vector>
using namespace std;
using Wide = __uint128_t;
using Vec = array<unsigned char, 24>;
using Rows = vector<Vec>;
struct Type {
  Rows rows;
  uint64_t count;
  int first;
};
int arrival(const Rows &a, const Rows &b, const Rows &c, unsigned target,
            const Rows &d = {}, const Rows &e = {}) {
  Vec pivot[21], pool[160];
  unsigned used = 0;
  int n = 0;
  for (auto rows : {&a, &b, &c, &d, &e})
    for (auto v : *rows)
      pool[n++] = v;
  for (int k = 1; k <= 3; k++) {
    int m = 0;
    for (int i = 0; i < n; i++) {
      Vec v = pool[i];
      bool placed = false;
      for (int j = 0; j < 21; j++) {
        if (!(v[j] & 1))
          continue;
        if (used >> j & 1) {
          for (int t = 0; t < 24; t++)
            v[t] -= pivot[j][t];
        } else {
          pivot[j] = v;
          used |= 1u << j;
          placed = true;
          break;
        }
      }
      if (!placed) {
        int nz = 0;
        for (auto &x : v) {
          x = (x & 7) >> 1;
          nz |= x;
        }
        if (nz)
          pool[m++] = v;
      }
    }
    for (int j = 0; j < 21; j++)
      if ((used & target) >> j & 1) {
        for (int t = j; t < 21; t++)
          target ^= unsigned(pivot[j][t] & 1) << t;
      }
    if (!target)
      return k;
    if (!m)
      return 4;
    n = m;
  }
  return 4;
}
void print(Wide a) {
  if (a >= 10)
    print(a / 10);
  cout << int(a % 10);
}
#ifndef FIVE_DIGITS
int main() {
  int N;
  unsigned f;
  cin >> N >> f;
  vector<Type> groups(N);
  for (auto &g : groups) {
    int n;
    cin >> g.count >> g.first >> n;
    assert(n <= 32);
    g.rows.resize(n);
    for (auto &v : g.rows)
      for (int j = 0; j < 21; j++) {
        int x;
        cin >> x;
        v[j] = x;
      }
  }
  vector<string> d(N);
  for (auto &row : d)
    cin >> row;

  struct Stats {
    Wide total[5][5] = {};
    long long cases = 0, solved = 0, minimal = 0;
    array<int, 4> sample[5][5] = {};
  };
  vector<Stats> results(N);
  vector<unsigned char> table(N * N * N);
  vector<vector<unsigned>> binary(N);
  for (int i = 0; i < N; i++)
    for (auto v : groups[i].rows) {
      unsigned x = 0;
      for (int j = 0; j < 21; j++)
        x |= (v[j] & 1u) << j;
      if (x)
        binary[i].push_back(x);
    }
  auto idx = [N](int i, int j, int k) { return (i * N + j) * N + k; };
  auto triple = [&](int i) {
    for (int j = 0; j < i; j++)
      for (int k = 0; k < j; k++) {
        int t = min({d[i][j], d[i][k], d[j][k]}) - '0';
        int v =
            t == 1 ? 1
                   : arrival(groups[i].rows, groups[j].rows, groups[k].rows, f);
        results[i].minimal += v < t;
        table[idx(i, j, k)] = v;
      }
  };
  auto four = [&](int i) {
    Stats &s = results[i];
    for (int j = 0; j < i; j++)
      for (int k = 0; k < j; k++) {
        int best = table[idx(i, j, k)];
        unsigned piv[21] = {};
        auto insert = [](unsigned *p, unsigned v) {
          while (v) {
            int b = __builtin_ctz(v);
            if (!p[b]) {
              p[b] = v;
              break;
            }
            v ^= p[b];
          }
        };
        if (best > 1)
          for (int h : {i, j, k})
            for (unsigned x : binary[h])
              insert(piv, x);
        for (int l = 0; l < k; l++) {
          int t = min({best, int(table[idx(i, j, l)]), int(table[idx(i, k, l)]),
                       int(table[idx(j, k, l)])});
          int r = t;
          if (t == 2) {
            unsigned p[21];
            copy(piv, piv + 21, p);
            for (unsigned x : binary[l])
              insert(p, x);
            unsigned v = f;
            while (v && p[__builtin_ctz(v)])
              v ^= p[__builtin_ctz(v)];
            if (!v)
              r = 1;
          } else if (t > 2) {
            s.solved++;
            r = arrival(groups[i].rows, groups[j].rows, groups[k].rows, f,
                        groups[l].rows);
          }
          assert(r <= t);
          if (r < t && !s.total[t][r])
            s.sample[t][r] = {groups[l].first, groups[k].first, groups[j].first,
                              groups[i].first};
          s.total[t][r] += Wide(groups[i].count) * groups[j].count *
                           groups[k].count * groups[l].count;
          s.cases++;
        }
      }
  };
  auto batch = [&](auto &fn) {
    vector<thread> tasks;
    for (int h = 0; h < 7; h++)
      tasks.emplace_back([&, h]() {
        for (int i = h; i < N; i += 7)
          fn(i);
      });
    for (auto &t : tasks)
      t.join();
  };
  batch(triple);
  batch(four);
  Stats all;
  for (auto &s : results) {
    all.cases += s.cases;
    all.solved += s.solved;
    all.minimal += s.minimal;
    for (int i = 1; i <= 4; i++)
      for (int j = 1; j <= i; j++) {
        if (!all.total[i][j])
          all.sample[i][j] = s.sample[i][j];
        all.total[i][j] += s.total[i][j];
      }
  }
  cout << all.cases << " " << all.solved << " " << all.minimal << "\n";
  for (int i = 1; i <= 4; i++)
    for (int j = 1; j <= i; j++) {
      cout << i << " " << j << " ";
      print(all.total[i][j]);
      for (auto b : all.sample[i][j])
        cout << " " << b;
      cout << "\n";
    }
}
#endif
