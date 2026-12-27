// Canonical names appear only in the common tie ordering. Rebuild the
// repaired price at the leaf for every syntactically possible order path.
#include "../fiftyfour/_shift.hpp"
#include <map>
using Branch = vector<pair<int, int>>;
constexpr array<int, 10> moving = {50, 51, 52, 54, 56, 57, 58, 60, 62, 63};
struct Builder {
  Schedule path;
  map<Branch, int> nodes;
  vector<Branch> edges;
  int leaves = 0;
  int gate(Walk &w, Mark x, int joint, int low) {
    if (!x.m) {
      ++leaves;
      Shift z(w.g, path, 18, 4);
      z.budget = 2048;
      Schedule improved;
      try {
        joint = z.run(improved)[0];
      } catch (Stop &) {
        assert(z.work == 2048);
      }
      // A discarded branch could in principle beat the feasible floor.
      assert(abs(joint - low) < 500);
      return joint - low;
    }
    vector<int> letters;
    pair<int, int> best{100, 100};
    for (auto k = w.g.record(x).arcs; k; k &= k - 1) {
      int i = 19 + countr_zero(k);
      auto y = w.g.next(x, i);
      pair<int, int> key{y.h, -y.q};
      if (key > best || !w.check(y, 8))
        continue;
      if (key < best)
        letters.clear();
      letters.push_back(i);
      best = key;
    }
    if (letters.empty())
      return 501;
    bool fixed = false;
    Branch branch;
    for (int i : letters) {
      if (!binary_search(moving.begin(), moving.end(), i)) {
        if (fixed)
          continue;
        fixed = true;
      }
      path[48 - popcount(x.m)] = i;
      int v = gate(w, w.g.next(x, i), joint + fee(x.h), low);
      branch.emplace_back(i, v);
      if (i < 50)
        break;
    }
    if (all_of(branch.begin(), branch.end(),
               [&](auto v) { return v.second == branch.front().second; }))
      return branch.front().second;
    auto [it, add] = nodes.try_emplace(branch, 1000 + int(edges.size()));
    if (add)
      edges.push_back(branch);
    return it->second;
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Trees t;
  Order o(identity_names());
  int id, low;
  Builder b;
  while (cin >> id >> low) {
    t.start(id);
    Walk w(t.g, o);
    bool ok = w.opening();
    assert(ok);
    b.path[0] = w.path[0];
    int h = b.gate(w, w.x, w.charge[0], low);
    assert(h >= 1000);
    cout << id << ' ' << h << '\n';
  }
  cout << -1 << ' ' << b.leaves << ' ' << b.edges.size() << '\n';
  for (auto &node : b.edges) {
    for (auto [i, h] : node)
      cout << i << ' ' << h << ' ';
    cout << '\n';
  }
}
