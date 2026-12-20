#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
// Enumerate all minimum vertex sets. Two different trees can induce the same
// collection of normalized intermediate forms.
using V = vector<int>;
using Sets = set<V>;
map<pair<int, int>, Sets> memo;
const Sets &solve(int x, int s) {
  auto [it, add] = memo.try_emplace({x, s});
  Sets &ans = it->second;
  if (!add)
    return ans;
  int k = dp[s][x];
  if (!k)
    ans.insert({x});
  for (auto y : g[x])
    if (dp[s][y] + 1 == k)
      for (auto w : solve(y, s)) {
        w.insert(lower_bound(w.begin(), w.end(), x), x);
        ans.insert(move(w));
      }
  for (int t = (s - 1) & s; t; t = (t - 1) & s)
    if (t < (s ^ t) && dp[t][x] + dp[t ^ s][x] == k)
      for (auto &u : solve(x, t))
        for (auto &v : solve(x, t ^ s)) {
          V w;
          set_union(u.begin(), u.end(), v.begin(), v.end(), back_inserter(w));
          assert(w.size() == size_t(k + 1));
          ans.insert(move(w));
        }
  assert(!ans.empty());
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
      auto &ans = solve(zs[j], 7);
      for (auto &w : ans)
        seen[j][w] |= 1 << i;
    }
  }
  for (auto &table : seen) {
    for (int mask = 1; mask < 16; mask++) {
      int n = 0;
      V example;
      for (auto &[v, m] : table)
        if ((m & mask) == mask) {
          n++;
          if (example.empty())
            example = v;
        }
      cout << n;
      for (int x : example)
        cout << " " << x;
      cout << "\n";
    }
  }
}
