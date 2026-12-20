// Worst-case weighted questions. Keep fee as the primary objective,
// then minimize worst depth over all equally cheap policies.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Mask = unsigned long long;
constexpr int inf = 100000;
struct Choice {
  int fee;
  Mask split;
};
struct Solver {
  vector<Mask> predicates, goals;
  unordered_map<Mask, Choice> memo;
  int fee(Mask x) const {
    int n = __builtin_popcountll(x) + 1;
    for (int i = 0; i < 6; i++)
      if (x & predicates[i])
        n += 3;
    return n;
  }
  bool solved(Mask s) {
    for (auto g : goals)
      if (!(s & ~g))
        return true;
    return false;
  }
  Choice solve(Mask s, int resets, int depth) {
    if (solved(s))
      return {0, 0};
    if (depth <= 0 || resets < 0)
      return {inf, 0};
    resets = min(resets, depth);
    Mask key = s | (Mask(resets) << 44) | (Mask(depth) << 48);
    auto p = memo.find(key);
    if (p != memo.end())
      return p->second;
    Choice result = {inf, 0};
    for (auto m : predicates) {
      auto a = s & m;
      if (!a || a == s)
        continue;
      for (auto x : {a, s ^ a}) {
        int cost = fee(x);
        if (cost >= result.fee)
          continue;
        int yes = solve(x, resets - 1, depth - 1).fee;
        if (cost + yes >= result.fee)
          continue;
        int no = solve(s ^ x, resets, depth - 1).fee;
        if (cost + max(yes, no) < result.fee)
          result = {cost + max(yes, no), x};
      }
    }
    return memo[key] = result;
  }
  void tree(Mask s, int r, int d) {
    auto [fee, x] = solve(s, r, d);
    cout << " " << x;
    if (x) {
      tree(x, r - 1, d - 1);
      tree(s ^ x, r, d - 1);
    }
  }
  void emit(int r) {
    Mask s = (Mask(1) << 44) - 1;
    int optimum = solve(s, r, 11).fee;
    int d = 0;
    while (solve(s, r, d).fee != optimum)
      ++d;
    cout << " " << optimum << " " << d;
    tree(s, r, d);
  }
};
int main() {
  int n;
  cin >> n;
  while (n--) {
    Solver a;
    a.predicates.resize(11);
    for (auto &k : a.predicates)
      cin >> k;
    int t;
    cin >> t;
    a.goals.resize(t);
    for (auto &k : a.goals)
      cin >> k;
    a.emit(0);
    a.emit(1);
    a.emit(11);
    cout << " " << a.memo.size() << "\n";
  }
}
