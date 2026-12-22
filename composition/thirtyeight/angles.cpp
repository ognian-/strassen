#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"

// Bit h records whether some optimum avoids subset h of the four named labels.
int memo[8][N];
vector<int> free_bits[N];

int possible(int s, int x) {
  int &v = memo[s][x];
  if (v >= 0)
    return v;
  int d = dp[s][x];
  if (!d)
    return v = 65535;
  int r = 0;
  for (int k = 0; k < int(g[x].size()); k++) {
    int y = g[x][k];
    if (dp[s][y] + 1 == d)
      r |= possible(s, y) & free_bits[x][k];
  }
  for (int a = (s - 1) & s; a; a = (a - 1) & s)
    if (a < (s ^ a) && dp[a][x] + dp[s ^ a][x] == d)
      r |= possible(a, x) & possible(s ^ a, x);
  assert(r);
  return v = r;
}

int main() {
  int p, q, n;
  while (cin >> p >> q >> n) {
    for (int x = 0; x < N; x++) {
      g[x].clear();
      free_bits[x].clear();
    }
    for (int i = 0, m; i < n; i++) {
      cin >> m;
      int avoid = 0;
      for (int j = 0; j < 16; j++)
        if (!(j >> i & 1))
          avoid |= 1 << j;
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m) {
          g[x].push_back(norm(x ^ m));
          free_bits[x].push_back(avoid);
        }
    }
    for (auto &r : memo)
      fill(r, r + N, -1);
    price(p, q);
    for (int z = 0; z < N; z++)
      if (__builtin_popcount(z ^ p) == 8 && __builtin_popcount(z ^ q) == 8)
        cout << z << " " << dp[7][z] << " " << possible(7, z) << "\n";
  }
}
