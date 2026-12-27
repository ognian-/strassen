#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <tuple>
#include <vector>

using namespace std;
using state = __uint128_t;
using flags = uint32_t;
using code = array<int, 6>;
constexpr int NS = 1024, K = 21, NB = 11, MAX = 136;
constexpr flags ALL = (1u << K) - 1;
constexpr int TYPES =
    12; // coded joint widths (8-10), individual adaptive cost (11)
// fixed 0,1,2. adaptive 1,2. raw cardinality, separate, joint
struct Game {
  int bit;
  vector<state> covers;
  state bins[NS][6]{};
};
struct Winner {
  int size = 99;
  int mask = -1;
  code bins{};
};
vector<Game> clients;
Winner best[TYPES][3][NB][K];
int lost[3][NB][10], nloss[3], cap[NS], raw[NS][2];
vector<int> above[NS];
vector<int> stock;
vector<code> partitions[7];
flags feasible[64][NS], success[MAX][11], branches[3][NB][11][64];
uint64_t avoided[64];
int bits(int i) { return popcount(unsigned(i)); }
int width(int n) { return bit_width(unsigned(n)); }
void input() {
  int n;
  cin >> n;
  clients.resize(n);
  for (auto &g : clients) {
    int m, z;
    cin >> g.bit >> m >> z;
    assert(m <= 128 && z > 0);
    for (int i = 0; i < m; i++) {
      int x;
      cin >> x;
      for (int u = 0; u < NS; u++)
        g.bins[u][bits(x & u)] |= state(1) << i;
    }
    for (int i = 0; i < z; i++) {
      uint64_t a, b;
      cin >> a >> b;
      g.covers.push_back(a | (state(b) << 64));
    }
  }
}
void prepare() {
  for (int m = 0; m < 64; m++)
    for (int j = 0; j < 64; j++)
      if (!(m & j))
        avoided[m] |= 1ULL << j;
  for (int k = 1; k <= 6; k++) {
    code C{};
    auto rec = [&](auto &self, int i, int t) -> void {
      if (i == k) {
        partitions[k].push_back(C);
        return;
      }
      for (int j = 0; j < min(4, t + 1); j++) {
        C[j] |= 1 << i;
        self(self, i + 1, max(t, j + 1));
        C[j] ^= 1 << i;
      }
    };
    rec(rec, 0, 0);
  }
  for (int d = 1; d < 32; d++)
    if (bits(d) <= 3) {
      int S = 1023;
      for (int i = 0; i < 5; i++)
        if (d >> i & 1)
          S ^= 3 << (2 * i);
      int h = bits(d) - 1;
      for (int q = 0; q < NB; q++) {
        int B = S | (q ? (1 << (q - 1)) : 0);
        auto p = find(stock.begin(), stock.end(), B);
        int idx = p - stock.begin();
        if (p == stock.end())
          stock.push_back(B);
        lost[h][q][nloss[h]] = idx;
      }
      ++nloss[h];
    }
  assert(stock.size() < MAX);
  for (int v = 0; v < NS; v++) {
    cap[v] = bits(v);
    for (int j = 0; j < (int)stock.size(); j++)
      if ((v & stock[j]) == v)
        above[v].push_back(j);
  }
}

// A cover permits all subsets of first levels disjoint from the levels
// of its uncovered states in the given second bucket.
void goods(int u, int n) {
  const int stop = 1 << n;
  for (int v = 0; v < NS; v++) {
    if (v == u) {
      for (int j = 0; j < stop; j++)
        feasible[j][v] = 0;
      continue;
    }
    for (int j = 0; j < stop; j++)
      feasible[j][v] = ALL;
    for (auto &g : clients) {
      uint64_t M = ~0ULL;
      for (auto Y : g.bins[v])
        if (Y) {
          uint64_t possible = 0;
          for (auto Z : g.covers) {
            int bad = 0;
            for (int l = 0; l < n; l++)
              bad |= int(bool(g.bins[u][l] & (Y & ~Z))) << l;
            possible |= avoided[bad];
            if (!bad)
              break;
          }
          M &= possible;
        }
      // Only the low 2^n bits represent real level subsets.
      uint64_t invalid = (~M) & (~0ULL >> (64 - stop));
      while (invalid) {
        feasible[countr_zero(invalid)][v] &= ~flags(g.bit);
        invalid &= invalid - 1;
      }
    }
  }
}

void table(const flags *available, const int *cost) {
  for (int i = 0; i < (int)stock.size(); i++)
    fill_n(success[i], 11, 0u);
  for (int v = 0; v < NS; v++)
    if (available[v])
      for (int i : above[v])
        success[i][cost[v]] |= available[v];
  for (int i = 0; i < (int)stock.size(); i++)
    for (int k = 1; k <= 9; k++)
      success[i][k] |= success[i][k - 1];
}

void record(flags *row, int type, int h, int q, int u, code C) {
  flags prior = 0;
  for (int k = 0; k <= 9; k++) {
    flags ok = row[k] & ~prior;
    while (ok) {
      int i = countr_zero(ok);
      auto &s = best[type][h][q][i];
      if (k < s.size)
        s = {k, u, C};
      ok &= ok - 1;
    }
    prior = row[k];
    if (prior == ALL)
      break;
  }
}
void aggregate(int type, int id, int u, code C) {
  for (int q = 0; q < NB; q++) {
    flags t[10];
    fill_n(t, 10, ALL);
    for (int h = 0; h < 3; h++) {
      for (int j = 0; j < nloss[h]; j++) {
        flags *p = success[lost[h][q][j]];
        for (int k = 0; k <= 9; k++)
          t[k] &= p[k];
      }
      if (type < 0) {
        for (int k = 0; k <= 9; k++)
          branches[h][q][k][id] = t[k];
      } else
        record(t, type, h, q, u, C);
    }
  }
}
int joint(int a, int b, int d, code C) {
  int count = 0;
  for (int g : C) {
    int S = 0;
    for (int i = 0; i < 6; i++)
      if (g >> i & 1) {
        int lo = max(0, i + d - a), hi = b - d + (i == 5 ? d : min(d, i));
        S |= (2 << hi) - (1 << lo);
      }
    count += bits(S);
  }
  return width(count - 1);
}
void solve(int u) {
  int n = min(6, cap[u] + 1);
  goods(u, n);
  for (int j = 1; j < (1 << n); j++) {
    table(feasible[j], cap);
    aggregate(-1, j, u, {});
  }
  for (int h = 0; h < 3; h++)
    for (int q = 0; q < NB; q++)
      for (int k = 0; k <= 9; k++)
        branches[h][q][k][0] = ALL;
  flags single[3][10][64]{};
  for (int j = 1; j < (1 << n); j++) {
    table(feasible[j], cap);
    for (int h = 0; h < 3; h++)
      for (int l = 0; l < nloss[h]; l++)
        single[h][l][j] = success[lost[h][0][l]][9];
  }
  for (auto C : partitions[n]) {
    for (int h = 0; h < 3; h++)
      for (int l = 0; l < nloss[h]; l++) {
        auto blk = single[h][l];
        blk[0] = ALL;
        flags x = (blk[C[0]] & blk[C[1]] & blk[C[2]] & blk[C[3]]);
        while (x) {
          int i = countr_zero(x);
          if (best[11][h][l][i].size)
            best[11][h][l][i] = {0, u, C};
          x &= x - 1;
        }
      }

    int type = C[2] ? 2 : C[1] ? 1 : 0;
    flags masks[NS];
    for (int v = 0; v < NS; v++)
      masks[v] = feasible[C[0]][v] & feasible[C[1]][v] & feasible[C[2]][v] &
                 feasible[C[3]][v];
    table(masks, cap);
    aggregate(type, 0, u, C);
    int lookup[11][11]{}, pos[NS];
    int a = cap[u];
    for (int b = 0; b <= 10; b++)
      for (int d = max(0, a + b - 10); d <= min(a, b); d++)
        lookup[b][d] = joint(a, b, d, C);
    for (int v = 0; v < NS; v++)
      pos[v] = lookup[cap[v]][bits(u & v)];
    table(masks, pos);
    aggregate(8 + type, 0, u, C);
    if (type == 0)
      continue;
    for (int h = 0; h < 3; h++)
      for (int q = 0; q < NB; q++) {
        flags row[10];
        for (int k = 0; k <= 9; k++) {
          auto A = branches[h][q][k];
          row[k] = A[C[0]] & A[C[1]] & A[C[2]] & A[C[3]];
        }
        record(row, type + 2, h, q, u, C);
      }
  }
  int sums[2][NS];
  flags exact[NS];
  code C{};
  for (int j = 0; j < n; j++)
    C[j] = 1 << j;
  for (int v = 0; v < NS; v++) {
    exact[v] = ALL;
    for (int i = 0; i < n; i++)
      exact[v] &= feasible[1 << i][v];
    int a = cap[u], b = cap[v], d = bits(u & v);
    sums[0][v] = width(a) + width(b);
    sums[1][v] = width((1 + a) * (1 + b) - d * (d + 1) - 1);
  }
  table(exact, cap);
  aggregate(5, 0, u, C);
  for (int j = 0; j < 2; j++) {
    table(exact, sums[j]);
    aggregate(6 + j, 0, u, C);
  }
}
int main() {
  input();
  prepare();
  for (int u = 0; u < NS; u++)
    solve(u);
  for (auto &L : best)
    for (auto &B : L)
      for (auto &P : B)
        for (auto x : P) {
          cout << x.size << ' ' << x.mask;
          for (int g : x.bins)
            cout << ' ' << g;
          cout << '\n';
        }
}
