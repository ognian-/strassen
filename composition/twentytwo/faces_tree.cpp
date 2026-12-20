#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
// Price every legal fourth terminal or recover one selected optimal tree.
int main() {
  int p, q, z, k;
  while (cin >> p >> q >> z >> k) {
    for (auto &v : g)
      v.clear();
    for (int m; k--;) {
      cin >> m;
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m)
          g[x].push_back(norm(x ^ m));
    }
    price(p, q);
    if (z < 0) {
      for (int w = 0; w < N; w++)
        if (__builtin_popcount(p ^ w) == 8 && __builtin_popcount(q ^ w) == 8)
          cout << dp[7][w] << " ";
    } else {
      edges.clear();
      visit(z, 7, true);
      assert(edges.size() == size_t(dp[7][z]));
      for (auto [x, y] : edges)
        cout << x << " " << y << " ";
    }
    cout << "\n";
  }
}
