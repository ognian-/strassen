#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
#include <chrono>
using Clock = chrono::steady_clock;
using Arc = pair<int, int>;
long long changes[8];
void update(const vector<Arc> &added) {
  for (int s : {1, 2, 4, 3, 5, 6, 7}) {
    vector<vector<int>> todo(64);
    auto relax = [&](int x, int c) {
      if (c >= dp[s][x])
        return;
      ++changes[s];
      dp[s][x] = c;
      todo[c].push_back(x);
    };
    for (auto [x, y] : added)
      relax(y, dp[s][x] + 1);
    for (int a = (s - 1) & s; a; a = (a - 1) & s)
      if (a < (s ^ a))
        for (int x = 0; x < N; x++)
          relax(x, dp[a][x] + dp[s ^ a][x]);
    for (int i = 0; i < 64; i++)
      for (int x : todo[i])
        if (dp[s][x] == i)
          for (int y : g[x])
            relax(y, i + 1);
  }
}
int main() {
  int p, q, left, right;
  while (cin >> p >> q >> left >> right) {
    for (auto &v : g)
      v.clear();
    auto add = [](int m, vector<Arc> *arcs) {
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m) {
          int y = norm(x ^ m);
          g[x].push_back(y);
          if (arcs)
            arcs->emplace_back(x, y);
        }
    };
    for (int i = 0, m; i < 29; i++) {
      cin >> m;
      add(m, nullptr);
    }
    auto start = Clock::now();
    auto elapsed = [&]() {
      auto t = Clock::now();
      auto r = chrono::duration_cast<chrono::nanoseconds>(t - start).count();
      start = t;
      return r;
    };
    price(p, q);
    auto base = elapsed();
    Dist common[8];
    copy(dp, dp + 8, common);
    auto saved = elapsed();
    int cert = 0;
    for (int mode : {1, 2, 3}) {
      vector<Arc> arcs;
      if (mode & 1)
        add(left, &arcs);
      if (mode & 2)
        add(right, &arcs);
      fill(changes, changes + 8, 0);
      start = Clock::now();
      copy(common, common + 8, dp);
      update(arcs);
      auto warm = elapsed();
      Dist result[8];
      copy(dp, dp + 8, result);
      start = Clock::now();
      price(p, q);
      auto cold = elapsed();
      for (int i = 1; i <= 7; i++)
        if (dp[i] != result[i])
          return 2;
      if (mode == 3)
        for (int x = 0; x < N; x++)
          if (__builtin_popcount(p ^ x) == 8 &&
              __builtin_popcount(q ^ x) == 8 && common[7][x] == dp[7][x])
            cert++;
      for (auto it = arcs.rbegin(); it != arcs.rend(); ++it)
        g[it->first].pop_back();
      cout << arcs.size() << " ";
      for (int s = 1; s <= 7; s++)
        cout << changes[s] << " ";
      cout << warm << " " << cold << " ";
    }
    cout << cert << " " << base << " " << saved << "\n";
  }
}
