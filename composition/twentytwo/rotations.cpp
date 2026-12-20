// Restore the common clades from the two sets of tight choices.
#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
#include <chrono>
using Bits = unsigned long long;
using Clock = chrono::steady_clock;
const int order[] = {1, 2, 4, 3, 5, 6, 7};
using Ties = array<vector<Bits>, 8>;
Ties store() {
  Ties t;
  for (int s : order) {
    t[s].resize(N);
    for (int x = 0; x < N; x++) {
      Bits bits = 0;
      int c = dp[s][x];
      for (int a = (s - 1) & s; a; a = (a - 1) & s)
        if (a < (s ^ a) && c == dp[a][x] + dp[s ^ a][x])
          bits |= 1ULL << (32 + a);
      int j = 0;
      for (int y : g[x]) {
        if (c == dp[s][y] + 1)
          bits |= 1ULL << j;
        ++j;
      }
      assert(!c || bits);
      t[s][x] = bits;
    }
  }
  return t;
}
long long bad, kept, lost, newties, splitlost, splitnew;
void repair(const Ties &t) {
  for (int s : order) {
    vector<vector<int>> seen(64), todo(64);
    for (int x = 0; x < N; x++)
      seen[dp[s][x]].push_back(x);
    vector<int> invalid;
    for (int i = 1; i < 64; i++)
      for (int x : seen[i]) {
        auto bits = t[s][x];
        bool ok = false;
        for (unsigned u = bits; u; u &= u - 1) {
          unsigned k = __builtin_ctz(u);
          if (k < g[x].size() && dp[s][g[x][k]] == i - 1) {
            ok = true;
            break;
          }
        }
        for (unsigned u = bits >> 32; u && !ok; u &= u - 1) {
          int a = __builtin_ctz(u);
          if (dp[a][x] + dp[s ^ a][x] == i)
            ok = true;
        }
        if (!ok) {
          dp[s][x] = 100;
          invalid.push_back(x);
        }
      }
    bad += invalid.size();
    auto relax = [&](int x, int c) {
      if (c < 64 && c < dp[s][x]) {
        dp[s][x] = c;
        todo[c].push_back(x);
      }
    };
    for (int x : invalid) {
      for (int y : g[x])
        relax(x, 1 + dp[s][y]);
      for (int a = (s - 1) & s; a; a = (a - 1) & s)
        if (a < (s ^ a))
          relax(x, dp[a][x] + dp[s ^ a][x]);
    }
    for (int i = 0; i < 64; i++)
      for (int x : todo[i])
        if (dp[s][x] == i)
          for (int y : g[x])
            relax(y, i + 1);
  }
}
void add(int m) {
  for (int x = 0; x < N; x++)
    if (!(m & x) || (m & x) == m)
      g[x].push_back(norm(x ^ m));
}
void pop(int m) {
  for (int x = 0; x < N; x++)
    if (!(m & x) || (m & x) == m)
      g[x].pop_back();
}
int main() {
  int p, q, left, right;
  while (cin >> p >> q >> left >> right) {
    for (auto &v : g)
      v.clear();
    for (int i = 0, m; i < 29; i++) {
      cin >> m;
      add(m);
    }
    auto start = Clock::now();
    auto elapsed = [&]() {
      return chrono::duration_cast<chrono::microseconds>(Clock::now() - start)
          .count();
    };
    price(p, q);
    auto cold = elapsed();
    Dist ref[8];
    copy(dp, dp + 8, ref);
    auto gold = store();
    vector<int> cost[2];
    long long warm = 0, prep = 0;
    bad = kept = lost = newties = splitlost = splitnew = 0;
    for (int m : {left, right}) {
      add(m);
      price(p, q);
      cost[m == right] = dp[7];
      start = Clock::now();
      auto t = store();
      prep += elapsed();
      pop(m);
      start = Clock::now();
      repair(t);
      warm += elapsed();
      auto final = store();
      assert(final == gold);
      for (int s : order) {
        assert(dp[s] == ref[s]);
        for (int x = 0; x < N; x++) {
          auto a = t[s][x], b = gold[s][x];
          kept += __builtin_popcountll(a & b);
          lost += __builtin_popcount(a & ~b);
          newties += __builtin_popcount(b & ~a);
          splitlost += __builtin_popcount((a & ~b) >> 32);
          splitnew += __builtin_popcount((b & ~a) >> 32);
        }
      }
    }
    int freq[3] = {}, ex[3] = {};
    for (int z = 0; z < N; z++)
      if (__builtin_popcount(p ^ z) == 8 && __builtin_popcount(q ^ z) == 8) {
        int i = cost[0][z] != cost[1][z] ? 0 : cost[0][z] != ref[7][z] ? 1 : 2;
        if (!freq[i]++)
          ex[i] = z;
      }
    cout << cold << " " << warm << " " << prep << " " << bad << " " << kept
         << " " << lost << " " << newties << " " << splitlost << " "
         << splitnew;
    for (int i = 0; i < 3; i++)
      cout << " " << freq[i];
    for (int z : ex) {
      cout << " " << z << " " << ref[7][z];
      for (int m : {left, right}) {
        add(m);
        price(p, q);
        edges.clear();
        visit(z, 7, true);
        assert(edges.size() == size_t(dp[7][z]));
        cout << " " << edges.size();
        for (auto [x, y] : edges)
          cout << " " << x << " " << y;
        pop(m);
      }
    }
    cout << "\n";
  }
}
