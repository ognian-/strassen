// Exact paid adaptive restoration using 6 chart predicates and 5 row bits.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using mask = uint64_t;
constexpr int K = 11;
constexpr int INF = 10000;
constexpr mask ALL = (mask(1) << 44) - 1;

struct Node {
  struct Cut {
    int yes, no, price, id;
  };
  mask state;
  vector<Cut> cuts;
  int dp[3][K + 1]{};
  bool terminal = false;
  int h;
  Node(mask s) : state(s), h(0) {}
};
struct Solver {
  vector<Node> nodes;
  array<mask, K> tests;
  unordered_map<mask, int> ids;
  array<int, 44> want;
  int fee(mask m) const {
    int f = 1 + popcount(m);
    for (int i = 0; i < 6; ++i)
      if (m & tests[i])
        f += 3;
    return f;
  }
  int build(mask s) {
    auto it = ids.find(s);
    if (it != ids.end())
      return it->second;
    Node v(s);
    for (int i = 0; i < K; ++i) {
      mask t = s & tests[i];
      if (!t || t == s)
        continue;
      int a = build(t), b = build(s ^ t);
      v.cuts.push_back({a, b, fee(t), 2 * i + 1});
      v.cuts.push_back({b, a, fee(s ^ t), 2 * i + 2});
      v.h = max(v.h, max(nodes[a].h, nodes[b].h) + 1);
    }
    assert(v.h <= K);
    int j = nodes.size();
    nodes.push_back(move(v));
    ids[s] = j;
    return j;
  }
  int charge(const Node::Cut &cut, int r, int d) const {
    auto &a = nodes[cut.yes];
    if (!a.terminal && r == 0)
      return INF;
    return cut.price +
           max(a.dp[r == 1 ? 0 : r][d - 1], nodes[cut.no].dp[r][d - 1]);
  }
  void replay(int i, int r, int d, vector<int> &word) const {
    auto &v = nodes[i];
    if (v.terminal) {
      word.push_back(0);
      return;
    }
    for (auto &cut : v.cuts) {
      if (charge(cut, r, d) == v.dp[r][d]) {
        word.push_back(cut.id);
        replay(cut.yes, r == 1 ? 0 : r, d - 1, word);
        replay(cut.no, r, d - 1, word);
        return;
      }
    }
    assert(false);
  }
  void solve() {
    for (auto &v : nodes) {
      int common = -1;
      for (mask u = v.state; u; u &= u - 1) {
        common &= want[countr_zero(u)];
        if (!common)
          break;
      }
      v.terminal = common;
      if (v.terminal) {
        for (auto &a : v.dp)
          fill(a, a + K + 1, 0);
        continue;
      }
      for (int r = 0; r < 3; r++) {
        auto &f = v.dp[r];
        f[0] = INF;
        for (int d = 1; d <= v.h; d++) {
          int price = INF;
          for (auto &cut : v.cuts)
            price = min(price, charge(cut, r, d));
          f[d] = price;
        }
        fill(f + v.h + 1, f + K + 1, f[v.h]);
      }
    }
    for (int r = 0; r < 3; r++) {
      auto &f = nodes.back().dp[r];
      if (f[K] >= INF) {
        cout << "-1 ";
        continue;
      }
      int d = find(f, f + K + 1, f[K]) - f;
      vector<int> word;
      replay(nodes.size() - 1, r, d, word);
      cout << f[K] << " " << d << " " << word.size() << " ";
      for (int k : word)
        cout << k << " ";
    }
    cout << "\n";
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  for (int h = 0; h < n; ++h) {
    Solver s;
    for (auto &p : s.tests)
      cin >> p;
    s.build(ALL);
    cout << s.nodes.size() << "\n";
    for (int j = 0; j < 8; ++j) {
      for (auto &m : s.want)
        cin >> m;
      s.solve();
    }
  }
}
