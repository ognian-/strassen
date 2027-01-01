// Joint physical byte and sweep menus. Edge dimensions follow LIX.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
#if defined(__SSE4_1__)
#include <smmintrin.h>
#endif
using namespace std;
using K = int64_t;
constexpr K Q = 1 << 24, INF = K(1) << 60;
constexpr int N = 11;
constexpr int den[N] = {1, 64, 32, 24, 16, 8, 4, 2, 1, 1, 0};
constexpr int num[N] = {0, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1};
using Costs = array<K, N>;
using Pick = array<int, 4>;
inline K fee(int k, K bytes, K reads) {
  return (den[k] * bytes + num[k] * reads) * Q + (den[k] ? reads : bytes);
}
using Counts = array<uint16_t, 1152>;
using Pair = array<int, 2>;
using Row = array<Costs, 12>;
uint64_t choose_[49][49];

struct Stream {
  int n;
  vector<Counts> before;
  unordered_map<unsigned, int> id;
  vector<Costs> cost;
  Stream(int n) : n(n), before(n + 1) {
    for (int i = 0; i < n; ++i) {
      int x, y;
      cin >> x >> y;
      int shifted[8];
      shifted[0] = x;
      for (int q = 1; q < 8; ++q) {
        int d = 1 << (q - 1);
        shifted[q] =
            ((x + (y < 0 ? -1 : 1) * ((abs(y) + d / 2) / d) + 512) & 1023) -
            512;
      }
      for (int m = 0; m < 144; ++m) {
        int U = 1 << (m / 12), V = 1 << (m % 12);
        bool bad = y < -V || y >= V;
        for (int q = 0; q < 8; ++q) {
          int j = 8 * m + q;
          before[i + 1][j] = before[i][j] + (bad || abs(shifted[q]) >= U);
        }
      }
    }
    id.reserve(3 * n);
    cost.reserve(3 * n);
  }
  Costs form(int i, int h, int want = -1, Pick *pick = nullptr) const {
    int term = i + h - 1;
    auto &A = before[term];
    auto &B = before[i];
    auto &C = before[term + 1];
    Costs best;
    best.fill(INF);
    for (int w = 2; w <= 24; ++w) {
      int escapes = 1 << 20, selected = -1, shift = -1;
      for (int u = max(1, w - 12); u <= min(12, w - 1); ++u) {
        int v = w - u, j = 8 * (12 * (u - 1) + v - 1);
        int c = 0, s = 0;
        if (i == 0)
          c = A[j] - B[j];
        else {
#if defined(__SSE4_1__)
          auto a = _mm_loadu_si128((const __m128i *)(&A[j]));
          auto b = _mm_loadu_si128((const __m128i *)(&B[j]));
          auto t = _mm_minpos_epu16(_mm_sub_epi16(a, b));
          c = _mm_extract_epi16(t, 0);
          s = _mm_extract_epi16(t, 1);
#else
          c = A[j] - B[j];
          for (int q = 1; q < 8; ++q)
            if (int(A[j + q] - B[j + q]) < c)
              c = A[j + q] - B[j + q], s = q;
#endif
        }
        c += C[j] - A[j];
        if (c < escapes && c <= (1 << v))
          escapes = c, selected = u, shift = s;
      }
      if (selected < 0)
        continue;
      int b = 4 + 8 * ((h * w + 22 * escapes + 63) / 64);
      int first = h * w % 2 ? escapes : (-3 * (h * w / 2)) & 31;
      int aligned = (h - 1) * (w & -w) / 64 + (escapes + 31 - first) / 32;
      int z = 2 * h + escapes + (b - 4) / 8 - 1 - aligned;
      for (int l = 0; l < N; ++l) {
        K k = fee(l, b, z);
        if (k >= best[l])
          continue;
        best[l] = k;
        if (want == l)
          *pick = {shift, selected, w - selected, escapes};
      }
    }
    return best;
  }
  const Costs &quote(int i, int h) {
    unsigned key = (unsigned(i) << 16) | unsigned(h);
    auto [p, fresh] = id.try_emplace(key, int(cost.size()));
    if (fresh)
      cost.push_back(form(i, h));
    return cost[p->second];
  }

  Costs solve(int a, int b, int want = -1) {
    Costs best;
    best.fill(INF);
    if (48 * b < n)
      return best;
    Costs curr[49]{}, nxt[49];
    uint64_t path[49]{}, cut = 0, next[49]{};
    int len = 0;
    for (int t = 0; t < 48; ++t) {
      for (int r = 0; r <= t + 1; ++r)
        nxt[r].fill(INF);
      uint64_t legal = 0;
      for (int r = 0; r <= t; ++r) {
        int h = n - (t - r) * a - r * b;
        if (1 <= h && h <= b)
          legal += choose_[t][r];
      }
      int opening = 1 + (bit_width(legal ? legal - 1 : 0) + 4) / 5;
      for (int r = 0; r <= t; ++r) {
        int i = (t - r) * a + r * b;
        if (i >= n || curr[r][0] == INF)
          continue;
        int h = n - i;
        if (h <= b) {
          auto &E = quote(i, h);
          for (int k = 0; k < N; ++k) {
            K w = curr[r][k] + E[k] + fee(k, 8, opening);
            if (w < best[k]) {
              best[k] = w;
              if (want == k)
                len = t + 1, cut = path[r];
            }
          }
        }
        if (t == 47)
          continue;
        for (int s = 0; s < 2; ++s) {
          int j = s ? b : a;
          if (j >= h || h - j > (47 - t) * b)
            continue;
          auto &E = quote(i, j);
          for (int k = 0; k < N; ++k) {
            K w = curr[r][k] + E[k];
            if (w < nxt[r + s][k]) {
              nxt[r + s][k] = w;
              if (want == k)
                next[r + s] = path[r] | (uint64_t(s) << t);
            }
          }
        }
      }
      for (int r = 0; r <= t + 1; ++r)
        curr[r] = nxt[r], path[r] = next[r];
    }
    if (want >= 0) {
      assert(len > 0);
      cout << best[want];
      int i = 0;
      for (int t = 0; t < len; ++t) {
        int h = t + 1 == len ? n - i : ((cut >> t & 1) ? b : a);
        Pick R{};
        form(i, h, want, &R);
        cout << " " << h;
        for (int x : R)
          cout << " " << x;
        i += h;
      }
      cout << "\n";
    }
    return best;
  }
};

void menus(const vector<Row> &M, int k) {
  constexpr int L = 4096;
  array<K, L> G, totals;
  G.fill(INF);
  array<int, L> chosen{};
  for (int i = 0; i < int(M.size()); ++i) {
    totals[0] = 0;
    for (int s = 1; s < L; ++s) {
      K t = min(INF, totals[s & (s - 1)] + M[i][countr_zero(unsigned(s))][k]);
      totals[s] = t;
      if (t < G[s])
        G[s] = t, chosen[s] = i;
    }
  }
  // A partition into at most l parts, taking the least uncovered index.
  array<K, L> prev, curr;
  int use[13][L]{};
  prev.fill(INF);
  prev[0] = 0;
  for (int l = 1; l <= 12; ++l) {
    curr[0] = 0;
    for (int s = 1; s < L; ++s) {
      K z = INF;
      int rest = s & (s - 1);
      for (int u = rest;; u = (u - 1) & rest) {
        K t = G[s ^ u] + prev[u];
        if (t < z)
          z = t, use[l][s] = s ^ u;
        if (!u)
          break;
      }
      curr[s] = z;
    }
    cout << curr.back();
    int s = L - 1, w[12]{};
    for (int q = l; s; --q) {
      int v = use[q][s];
      assert(q > 0 && v);
      for (int j = 0; j < 12; ++j)
        if (v >> j & 1)
          w[j] = chosen[v];
      s ^= v;
    }
    for (int i : w)
      cout << " " << i;
    cout << "\n";
    prev = curr;
  }
}

int main() {
  for (int i = 0; i <= 48; ++i) {
    choose_[i][0] = choose_[i][i] = 1;
    for (int j = 1; j < i; ++j)
      choose_[i][j] = choose_[i - 1][j] + choose_[i - 1][j - 1];
  }
  int count;
  cin >> count;
  vector<Pair> lengths(count);
  for (auto &[a, b] : lengths)
    cin >> a >> b;
  vector<Row> grid(count);
  int mode;
  cin >> mode;
  for (int f = 0; f < 12; ++f) {
    int n;
    cin >> n;
    if (!n)
      continue;
    Stream S(n);
    if (mode) {
      int q;
      cin >> q;
      while (q--) {
        int i, k;
        cin >> i >> k;
        S.solve(lengths[i][0], lengths[i][1], k);
      }
    } else {
      for (int i = 0; i < count; ++i) {
        auto [a, b] = lengths[i];
        auto row = grid[i][f] = S.solve(a, b);
        for (auto z : row)
          cout << z << " ";
        cout << "\n";
      }
      cerr << f << " " << S.id.size() << "\n";
    }
  }
  if (!mode)
    for (int k = 0; k < N; ++k)
      menus(grid, k);
}
