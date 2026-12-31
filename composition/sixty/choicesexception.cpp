// Literal connected subgraphs in a contracted clade graph, including tied
// minima. Terminal x is the free attachment. Edges have positive cost one.
#include <bit>
#include <cassert>
#include <cstdio>
#include <vector>
constexpr int N = 4096;
using namespace std;
struct Edge {
  int to, allow;
};
static vector<Edge> edges[N];
static int id[65536], roots[8][N], ways[8][N];
static int norm(int x) { return x < 32768 ? x : x ^ 65535; }
int main() {
  int p, q, d;
  while (scanf("%d%d%d", &p, &q, &d) == 3) {
    int w[30];
    for (auto &t : w)
      assert(scanf("%d", &t) == 1);
    int n = 0;
    for (int x = 0; x < 32768; x++) {
      id[x] = -1;
      if (!(x & d) || (x & d) == d) {
        id[x] = n;
        edges[n++].clear();
      }
    }
    assert(n == N && id[p] >= 0 && id[q] >= 0);
    for (int x = 0; x < 32768; x++) {
      if (id[x] < 0)
        continue;
      for (int t : w) {
        if ((x & t) && (x & t) != t)
          continue;
        int j = id[norm(x ^ t)];
        if (j < 0)
          continue;
        int avoid = 0;
        for (int b = 0; b < 4; b++)
          if ((t & (b < 3 ? w[b] : d)) == t)
            avoid |= 1 << b;
        int allow = 0;
        for (int k = 0; k < 16; k++)
          if (!(k & avoid))
            allow |= 1 << k;
        edges[id[x]].push_back({j, allow});
      }
    }
    for (int a = 1; a < 8; a++) {
      vector<int> levels[64];
      auto relax = [&](int j, int h, int r) {
        if (h < roots[a][j]) {
          assert(h < 64);
          roots[a][j] = h;
          ways[a][j] = r;
          levels[h].push_back(j);
        } else if (h == roots[a][j])
          ways[a][j] |= r;
      };
      for (int j = 0; j < N; j++) {
        roots[a][j] = 100;
        ways[a][j] = 0;
        if (a == 1 || a == 2 || a == 4) {
          if (j == (a == 1 ? 0 : a == 2 ? id[p] : id[q]))
            relax(j, 0, 65535);
        } else {
          for (int t = (a - 1) & a; t; t = (t - 1) & a)
            if (t < (a ^ t))
              relax(j, roots[t][j] + roots[a ^ t][j],
                    ways[t][j] & ways[a ^ t][j]);
        }
      }
      for (int h = 0; h < 64; h++)
        for (int j : levels[h])
          if (roots[a][j] == h)
            for (auto [k, r] : edges[j])
              relax(k, h + 1, ways[a][j] & r);
    }
    for (int x = 0; x < 32768; x++)
      if (int j = id[x]; j >= 0 && popcount(unsigned(x ^ p)) == 8 &&
                          popcount(unsigned(x ^ q)) == 8) {
        assert(ways[7][j] & 1);
        printf("%d %d %d\n", x, roots[7][j], ways[7][j]);
      }
    puts("-");
  }
}
