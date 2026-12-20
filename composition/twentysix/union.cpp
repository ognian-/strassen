// A conditioned source-color obstruction, also valid for covers in which
// several histories ending at one physical mask occupy different states.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_main
#include "../twentyfive/union.cpp"
#undef main
#pragma GCC diagnostic pop
struct Augment {
  int ng;
  array<int, P> adj{};
  map<int, bool> seen;
  int masks[P + 1] = {};
  bool test(int m, int used, int k) {
    if (k == P)
      return true;
    for (int i = 0; i <= used && i < ng; i++)
      if (!(adj[k] & masks[i]) && !(i == 0 && (m >> k & 1))) {
        masks[i] |= 1 << k;
        bool ok = test(m, max(i + 1, used), k + 1);
        masks[i] ^= 1 << k;
        if (ok)
          return true;
      }
    return false;
  }
  bool possible(int m) {
    if (!seen.count(m))
      seen[m] = test(m, 1, 0);
    return seen[m];
  }
};
struct Proof {
  int x, y;
  Graph added;
  vector<int> alternatives;
};
#include "rectangles.hpp"
int main() {
  Charts charts;
  for (int menu = 0; menu < 24; menu++) {
    int j, n, extras;
    cin >> j >> n;
    vector<int> w(n), chi(N), busy(N);
    for (int &m : w)
      cin >> m >> chi[m];
    cin >> extras;
    vector<int> previous;
    for (int i = 0; i < extras; i++) {
      int p, m;
      cin >> p >> m;
      busy[p] = 1;
      previous.push_back(m);
    }
    auto g = charts.read(j);
    Rules a(N);
    for (int m = 0; m < N; m++)
      for (int i = 0; i < P; i++)
        for (int d = 0; d < 2; d++) {
          auto x = abs(g[m | A][2 * i][d]), y = abs(g[m | B][2 * i][d]);
          int bit = 1 << (2 * i + d);
          if (x < y)
            a[m].one |= bit;
          if (x > y)
            a[m].two |= bit;
          if (g[m | A][2 * i + 1][d] != g[m | B][2 * i + 1][d])
            assert(abs(g[m | A][2 * i + 1][d]) == abs(g[m | B][2 * i + 1][d]));
        }
    auto s = lower_colors(a);
    auto h = incompatible(a);
    auto clash = [&](int x, int y) { return h[x][y / 64] >> (y % 64) & 1; };
    for (int m : w) {
      assert(int(color(s[m]).size()) == chi[m]);
      for (int y : w)
        if (y != m)
          assert(clash(m, y));
    }
    vector<array<int, 4>> fields(N);
    for (int m = 0; m < N; m++)
      for (int i = 0; i < P; i++)
        for (int k = 0; k < 4; k++)
          if ((k & 1 ? a[m].two : a[m].one) >> (2 * i + k / 2) & 1)
            fields[m][k] |= 1 << i;
    vector<Proof> proofs;
    long long trials = 0;
    for (int x = N - 1; x >= 0; x--) {
      cout << a[x].one << " " << a[x].two << " ";
      if (chi[x])
        continue;
      int y = -1;
      for (int t : w)
        if (!clash(x, t)) {
          if (y >= 0) {
            y = -1;
            break;
          }
          y = t;
        }
      if (y < 0 || busy[y])
        continue;
      if (any_of(previous.begin(), previous.end(),
                 [&](int p) { return !clash(x, p); }))
        continue;
      int bad[12] = {};
      int tmax = (N - 1) ^ (x & y);
      for (int t = tmax;; t = (t - 1) & tmax) {
        trials++;
        for (int k = 0; k < 4; k++) {
          int right = fields[y | t][k ^ 1];
          if (right)
            for (int b = fields[x | t][k]; b; b &= b - 1)
              bad[__builtin_ctz(b)] |= right;
        }
        if (!t)
          break;
      }
      Augment r;
      r.ng = chi[y];
      for (int i = 0; i < 12; i++)
        for (int j = 0; j < i; j++)
          if (s[y] & pair_bit(i, j))
            r.adj[i] |= 1 << j;
      Graph added = 0;
      for (int i = 0; i < P; i++)
        for (int k = 0; k < i; k++) {
          if (!(s[x] & pair_bit(i, k)) && !r.possible(bad[i] | bad[k]))
            added |= pair_bit(i, k);
        }
      if (!added)
        continue;
      vector<int> options;
      for (int m = x; m; m = (m - 1) & x)
        if (chi[m] && !busy[m] && m != y &&
            int(color(s[m] | added).size()) > chi[m])
          options.push_back(m);
      if (!options.empty())
        proofs.push_back({x, y, added, options});
    }
    cout << "\n";
    assert(trials <= 500000000);
    vector<array<int, 5>> best;
    int joins = 0;
    for (int seed = 0; seed < 32; seed++) {
      vector<int> order(proofs.size());
      iota(order.begin(), order.end(), 0);
      if (seed)
        sort(order.begin(), order.end(), [&](int a, int b) {
          return shuffled(a, seed) < shuffled(b, seed);
        });
      vector<array<int, 5>> used;
      auto assigned = busy;
      for (int i : order) {
        auto &p = proofs[i];
        if (assigned[p.y])
          continue;
        if (any_of(used.begin(), used.end(),
                   [&](auto v) { return !clash(p.x, v[0]); }))
          continue;
        for (int m : p.alternatives) {
          ++joins;
          if (assigned[m])
            continue;
          assigned[m] = assigned[p.y] = 1;
          int cost = color(s[m] | p.added).size();
          used.push_back({p.x, p.y, m, chi[m], cost});
          break;
        }
      }
      if (used.size() > best.size())
        best = used;
    }
    cout << j << " " << trials << " " << proofs.size() << " " << joins;
    for (auto &r : best)
      for (int i : r)
        cout << " " << i;
    cout << "\n";
    trial(a);
  }
}
