#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
// Bit i means that every optimum needs label i. Intersect across tied
// alternatives, union across two required subtrees.
int saved[8][N];
vector<int> label[N];
int mandatory(int s, int x) {
  int &v = saved[s][x];
  if (v >= 0)
    return v;
  int d = dp[s][x];
  if (!d)
    return v = 0;
  int r = -1;
  for (int k = 0; k < int(g[x].size()); k++) {
    int y = g[x][k];
    if (dp[s][y] + 1 == d)
      r &= mandatory(s, y) | (1 << label[x][k]);
  }
  for (int a = (s - 1) & s; a; a = (a - 1) & s)
    if (a < (s ^ a) && dp[a][x] + dp[s ^ a][x] == d)
      r &= mandatory(a, x) | mandatory(s ^ a, x);
  assert(r >= 0);
  return v = r;
}
int main() {
  int p, q, n;
  while (cin >> p >> q >> n) {
    for (int x = 0; x < N; x++) {
      g[x].clear();
      label[x].clear();
    }
    for (int i = 0, m; i < n; i++) {
      cin >> m;
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m) {
          g[x].push_back(norm(x ^ m));
          label[x].push_back(i);
        }
    }
    for (auto &r : saved)
      fill(r, r + N, -1);
    price(p, q);
    for (int z = 0; z < N; z++)
      if (__builtin_popcount(z ^ p) == 8 && __builtin_popcount(z ^ q) == 8)
        cout << z << " " << dp[7][z] << " " << mandatory(7, z) << "\n";
  }
}
