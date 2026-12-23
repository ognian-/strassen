#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <unordered_set>
#include <vector>
using namespace std;
using U = unsigned long long;
struct Edge {
  int i, j;
  vector<U> terms;
};
int main() {
  int m;
  cin >> m;
  vector<Edge> G(m);
  for (auto &e : G) {
    int n;
    cin >> e.i >> e.j >> n;
    e.terms.resize(n);
    for (U &x : e.terms)
      cin >> x;
  }
  U a, b, r, free;
  while (cin >> a >> b >> r >> free) {
    vector<vector<pair<U, int>>> rules;
    for (auto &e : G) {
      vector<pair<U, int>> R;
      for (U x : e.terms)
        R.emplace_back(x, ((x & a) == a && a) ^ ((x & b) == b && b));
      rules.push_back(move(R));
    }
    auto check = [&](U x) {
      array<unsigned, 24> adj[2]{};
      for (int j = 0; j < m; j++) {
        int p = 0;
        for (auto [t, h] : rules[j]) {
          p |= 1 << (h ^ (popcount(x & t) & 1));
          if (p == 3)
            break;
        }
        auto &e = G[j];
        for (int k = 0; k < 2; k++)
          if ((p >> k) & 1) {
            adj[k][e.i] |= 1u << e.j;
            adj[k][e.j] |= 1u << e.i;
          }
      }
      for (auto &A : adj) {
        auto solve = [&](auto &&self, unsigned mask, array<unsigned, 24> c,
                         int next) -> bool {
          if (!mask)
            return true;
          int score = -1, p = -1;
          for (unsigned u = mask; u; u &= u - 1) {
            int i = countr_zero(u),
                v = 32 * popcount(c[i]) + popcount(A[i] & mask);
            if (v > score)
              score = v, p = i;
          }
          mask ^= 1u << p;
          for (unsigned options = ((1u << min(14, next + 1)) - 1) & ~c[p];
               options; options &= options - 1) {
            unsigned bit = options & -options;
            auto t = c;
            for (unsigned k = mask & A[p]; k; k &= k - 1)
              t[countr_zero(k)] |= bit;
            if (self(self, mask, t, max(next, int(bit_width(bit)))))
              return true;
          }
          return false;
        };
        if (!solve(solve, (1u << 24) - 1, {}, 0))
          return false;
      }
      return true;
    };
    vector<U> border{0};
    while (!border.empty()) {
      unordered_set<U> good;
      vector<U> bad;
      for (U x : border) {
        if (check(r | x))
          good.insert(x);
        else
          bad.push_back(x);
      }
      cout << border.size() << " " << bad.size() << " ";
      for (int i = 0; i < min(4, int(bad.size())); i++)
        cout << bad[i] << " ";
      vector<U> out;
      for (U x : border)
        if (good.contains(x)) {
          for (U bits = free; bits; bits &= bits - 1) {
            U y = bits & -bits;
            if (y <= x)
              continue;
            U z = x;
            for (; z; z &= z - 1)
              if (!good.contains((x | y) ^ (z & -z)))
                break;
            if (!z)
              out.push_back(x | y);
          }
        }
      border.swap(out);
    }
    cout << 0 << endl;
  }
}
