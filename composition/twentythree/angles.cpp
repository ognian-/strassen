#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
// Price every fourth terminal and transport the canonical path on both sides.
int main() {
  int p, q, n;
  while (cin >> p >> q >> n) {
    for (auto &v : g)
      v.clear();
    for (int m; n--;) {
      cin >> m;
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m)
          g[x].push_back(norm(x ^ m));
    }
    price(p, q);
    for (int z = 0; z < N; z++)
      if (__builtin_popcount(z ^ p) == 8 && __builtin_popcount(z ^ q) == 8) {
        edges.clear();
        visit(z, 7, true);
        assert(edges.size() == size_t(dp[7][z]));
        cout << z << " " << edges.size();
        for (auto [x, y] : edges)
          cout << " " << x << " " << y;
        cout << "\n";
      }
  }
}
