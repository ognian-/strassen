#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_set>
#include <vector>
using namespace std;
using B = uint64_t;
// Give the output side an oracle that drains every product immediately.
// A gate may overwrite a register only on the last use of its contents.
struct Graph {
  int n = 0, key[2][512] = {};
  B child[63] = {}, parent[63] = {}, adj[63] = {};
  void gate(int a, int b) {
    B m = (a ? B(1) << (a - 1) : 0) | (b ? B(1) << (b - 1) : 0);
    child[n] = adj[n] = m;
    while (m) {
      int i = __builtin_ctzll(m);
      m &= m - 1;
      adj[i] |= B(1) << n;
      parent[i] |= B(1) << n;
    }
    ++n;
  }

  unordered_set<B> seen;
  // The mask of remaining nodes determines the live cut uniquely.
  bool rec(B rem, B live) {
    if (!rem)
      return true;
    if (!seen.insert(rem).second)
      return false;
    B choices = rem;
    while (choices) {
      int j = __builtin_ctzll(choices);
      B bit = B(1) << j;
      choices ^= bit;
      if (child[j] & rem)
        continue;
      B nextlive = live;
      for (B m = child[j]; m; m &= m - 1)
        if (!(parent[__builtin_ctzll(m)] & (rem ^ bit)))
          nextlive &= ~(m & -m);
      if (__builtin_popcountll(nextlive) >= 2)
        continue;

      if (rec(rem ^ bit, nextlive | (parent[j] ? bit : 0)))
        return true;
    }
    return false;
  }
  // Independent connected components can be run serially.
  bool solve() {
    B rem = (B(1) << n) - 1;
    while (rem) {
      B m = rem & -rem, w = m;
      while (w) {
        int j = __builtin_ctzll(w);
        w = (w & (w - 1)) | (adj[j] & ~m);
        m |= adj[j];
      }
      if (!rec(m, 0))
        return false;
      rem ^= m;
    }
    return true;
  }
};
using Gate = array<int, 3>;
int main() {
  int i;
  char c;
  while (cin >> c >> i) {
    int x[15], y[15];
    for (int j = 0; j < 15; j++)
      cin >> x[j] >> y[j];
    vector<vector<Gate>> A[2];
    for (int j = 0; j < 2; j++) {
      int n, m;
      cin >> n >> m;
      assert(0 < m && m <= 20);
      A[j].resize(n, vector<Gate>(m));
      for (auto &L : A[j])
        for (auto &[x, y, z] : L)
          cin >> x >> y >> z;
    }
    int count = 0;
    for (auto &u : A[0])
      for (auto &v : A[1]) {
        Graph g;
        for (auto &[a, b, c] : u)
          g.gate(g.key[0][b], g.key[0][c]), g.key[0][a] = g.n;
        for (auto &[a, b, c] : v)
          g.gate(g.key[1][b], g.key[1][c]), g.key[1][a] = g.n;
        for (int j = 0; j < 15; j++)
          g.gate(g.key[0][x[j]], g.key[1][y[j]]);
        if (g.solve())
          ++count;
      }
    cout << i << " " << A[0].size() << " " << A[1].size() << " " << count
         << endl;
  }
}
