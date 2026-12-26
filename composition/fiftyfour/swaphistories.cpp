// Shortest named tuples, grouped edit words and all order-preserving
// interleavings.
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <gmpxx.h>
#include <vector>
using namespace std;
using id = uint16_t;
using wide = unsigned long;
constexpr int K = 9;
struct Entry {
  int cost = 100;
  array<id, K> used{};
  mpz_class endpoints, grouped, mixed;
};

int main() {
  id n, m;
  assert(fread(&n, 2, 1, stdin) == 1 && fread(&m, 2, 1, stdin) == 1);
  vector<id> T(size_t(n) * m);
  assert(fread(T.data(), 2, T.size(), stdin) == T.size());
  vector<Entry> prior(n);
  prior[0].cost = 0;
  prior[0].endpoints = prior[0].grouped = prior[0].mixed = 1;
  wide choose[91][11]{};
  for (int d = 0; d <= 90; d++) {
    choose[d][0] = 1;
    for (int h = 1; h <= 10 && h <= d; h++)
      choose[d][h] = choose[d - 1][h] + choose[d - 1][h - 1];
  }
  for (int k = 0; k < K; k++) {
    vector<Entry> next(n);
    vector<array<uint32_t, 3>> add(m);
    assert(fread(add.data(), 12, m, stdin) == m);
    for (int u = 0; u < n; u++) {
      auto &a = prior[u];
      if (a.cost == 100)
        continue;
      for (int x = 0; x < m; x++) {
        auto [d, b, g] = add[x];
        int c = a.cost + d;
        auto &e = next[T[u * m + x]];
        if (c > e.cost)
          continue;
        wide h = choose[c][d] * g;
        assert(d <= 10 && g && h / g == choose[c][d]);
        if (c < e.cost) {
          e.cost = c;
          e.used = a.used;
          e.used[k] = x;
          e.endpoints = a.endpoints * b;
          e.grouped = a.grouped * g;
          e.mixed = a.mixed * h;
        } else {
          mpz_addmul_ui(e.endpoints.get_mpz_t(), a.endpoints.get_mpz_t(), b);
          mpz_addmul_ui(e.grouped.get_mpz_t(), a.grouped.get_mpz_t(), g);
          mpz_addmul_ui(e.mixed.get_mpz_t(), a.mixed.get_mpz_t(), h);
        }
      }
    }
    prior.swap(next);
  }
  for (int v = 1; v < n; v++) {
    auto &e = prior[v];
    assert(e.cost <= 90);
    gmp_printf("%d %Zd %Zd %Zd", e.cost, e.endpoints.get_mpz_t(),
               e.grouped.get_mpz_t(), e.mixed.get_mpz_t());
    for (auto x : e.used)
      printf(" %d", x);
    puts("");
  }
}
