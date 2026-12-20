#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
namespace digits {
using Z = int64_t;
constexpr int N = 1 << 14, P = 12;
constexpr int A = 1 << 12, B = 1 << 13;
using Reading = array<Z, 2>;
using Pair = array<Reading, 2 * P>;
using Grid = vector<Pair>;
struct Frame {
  int width;
  vector<array<unsigned char, 4>> rank;
};
struct Charts {
  vector<Frame> records;
  vector<array<int, 14>> menus;
  Charts() {
    int n;
    cin >> n;
    menus.resize(n);
    records.resize(P);
    for (auto &c : records) {
      cin >> c.width;
      c.rank.resize(1 << 16);
      for (auto &r : c.rank)
        for (auto &x : r) {
          int a;
          cin >> a;
          x = a;
        }
    }
    for (auto &menu : menus)
      for (auto &x : menu)
        cin >> x;
  }
  Grid read(int k) const {
    Grid g(N);
    auto axes = menus[k];
    for (int z = 0; z < 2; z++) {
      if (z)
        axes[13] = axes[12];
      vector<int> index(N);
      for (int m = 1; m < N; m++)
        index[m] = index[m & (m - 1)] | (1 << axes[__builtin_ctz(m)]);
      for (int i = 0; i < P; i++)
        for (int m = 0; m < N; m++) {
          const auto &f = records[i];
          auto r = f.rank[index[m]];
          for (int d = 0; d < 2; d++) {
            Z a = Z(1) << (f.width - r[d]), b = Z(1) << (f.width - r[d + 2]);
            g[m][2 * i + z][d] = __builtin_parity(m) ? b - a : a - b;
          }
        }
    }
    for (int b = 1; b < N; b <<= 1)
      for (int m = 0; m < N; m++)
        if (m & b)
          for (int j = 0; j < 2 * P; j++)
            for (int d = 0; d < 2; d++)
              g[m][j][d] += g[m ^ b][j][d];
    return g;
  }
};
} // namespace digits
