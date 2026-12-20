#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
// Enumerate all minimum and one-extra trimmed vertex sets. Two different trees
// can induce the same collection of normalized intermediate forms.
using V = vector<int>;
using Sets = set<V>;
map<tuple<int, int, int>, Sets> memo;
const Sets &solve(int x, int s, int k) {
  auto [it, add] = memo.try_emplace({x, s, k});
  Sets &ans = it->second;
  if (!add)
    return ans;
  if (dp[s][x] > k)
    return ans;
  if (!k)
    ans.insert({x});
  for (auto y : g[x])
    if (dp[s][y] + 1 <= k)
      for (auto w : solve(y, s, k - 1)) {
        if (binary_search(w.begin(), w.end(), x))
          continue;
        w.insert(lower_bound(w.begin(), w.end(), x), x);
        ans.insert(move(w));
      }
  for (int t = (s - 1) & s; t; t = (t - 1) & s)
    if (t < (s ^ t))
      for (int i = dp[t][x]; i + dp[t ^ s][x] <= k; ++i)
        for (auto &u : solve(x, t, i))
          for (auto &v : solve(x, t ^ s, k - i)) {
            V w;
            set_union(u.begin(), u.end(), v.begin(), v.end(), back_inserter(w));
            if (w.size() != size_t(k + 1))
              continue;
            ans.insert(move(w));
          }

  return ans;
}
int main() {
  int p, q;
  cin >> p >> q;
  V zs(16);
  for (int &z : zs)
    cin >> z;
  vector<map<V, int>> seen(zs.size());
  for (int i = 0; i < 4; i++) {
    for (auto &a : g)
      a.clear();
    int n;
    cin >> n;
    for (int a = 0, m; a < n; a++) {
      cin >> m;
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m)
          g[x].push_back(norm(x ^ m));
    }
    price(p, q);
    for (int j = 0; j < 16; j++) {
      memo.clear();
      for (int t = 0; t <= 1; t++) {
        auto &ans = solve(zs[j], 7, dp[7][zs[j]] + t);
        for (auto &w : ans)
          seen[j][w] |= 1 << i;
      }
    }
  }
  for (int j = 0; j < 16; ++j)
    for (auto &[v, m] : seen[j]) {
      cout << j << " " << m;
      for (int a : v)
        cout << " " << a;
      cout << "\n";
    }
}
