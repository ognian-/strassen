// Strict improvement over an incumbent. The required linear forms are
// fixed. Search sets of hidden parents up to the remaining gate budget.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
struct Search {
  vector<vector<pair<int, int>>> rules;
  vector<int> nodes, hidden;
  vector<char> selected, live;
  int root;
  unordered_set<long long> seen;
  bool visit(int left) {
    auto key = hidden;
    sort(key.begin(), key.end());
    long long k = 0;
    for (int i : key)
      k = 2048 * k + i + 1;
    if (!seen.insert(k).second)
      return false;
    for (int i : nodes)
      live[i] = i < 9;
    bool changed = true;
    int missing = nodes.size() - 9;
    while (changed) {
      changed = false;
      for (int i : nodes)
        if (!live[i]) {
          for (auto [u, v] : rules[i])
            if (selected[u] && selected[v] && live[u] && live[v]) {
              live[i] = true;
              changed = true;
              --missing;
              break;
            }
        }
    }
    if (!missing)
      return true;
    if (!left)
      return false;
    // Every selected node must eventually have a pair. Branch first on
    // any unmet obligation. For a cycle use the first new derivable node.
    int first = -1;
    for (int i : nodes)
      if (!live[i]) {
        bool ready = false;
        for (auto [u, v] : rules[i])
          if (selected[u] && selected[v]) {
            ready = true;
            break;
          }
        if (!ready) {
          first = i;
          break;
        }
      }
    vector<pair<int, int>> branches;
    for (int i : nodes)
      if (!live[i] && (first < 0 || i == first)) {
        for (auto [u, v] : rules[i]) {
          if (first < 0 &&
              ((selected[u] && !live[u]) || (selected[v] && !live[v])))
            continue;
          if (selected[u])
            swap(u, v);
          if (selected[u])
            continue;
          if (selected[v])
            v = -1;
          if (v < 0 || left >= 2)
            branches.emplace_back(u, v);
        }
      }
    for (auto [u, v] : branches) {
      for (int i : {u, v})
        if (i >= 0) {
          nodes.push_back(i);
          hidden.push_back(i);
          selected[i] = 1;
        }
      if (visit(left - 1 - (v >= 0)))
        return true;
      for (int i : {v, u})
        if (i >= 0) {
          selected[i] = 0;
          nodes.pop_back();
          hidden.pop_back();
        }
    }
    return false;
  }
  void run(int n, int bound) {
    assert(n < 2048 && bound <= 4 && bound >= 1);
    vector<int> code(n);
    unordered_map<int, int> ids;
    for (int i = 0; i < n; ++i) {
      cin >> code[i];
      ids[code[i]] = i;
    }
    assert(int(ids.size()) == n);
    rules.resize(n);
    live.resize(n);
    selected.resize(n);
    for (int i = 0; i < n; i++) {
      if (i < root) {
        nodes.push_back(i);
        selected[i] = 1;
      }
      for (int j = 0; j < n; j++)
        if (i != j)
          for (int sign : {1, -1}) {
            auto it = ids.find(abs(code[i] + sign * code[j]));
            if (it != ids.end() && it->second > j && it->second != i)
              rules[i].emplace_back(j, it->second);
          }
    }
    long long states = 0;
    for (int d = 0; d < bound; d++) {
      seen.clear();
      bool ok = visit(d);
      states += seen.size();
      if (ok) {
        cout << states << " " << d;
        for (int i : hidden)
          cout << " " << i;
        cout << "\n";
        return;
      }
    }
    cout << states << " -1\n";
  }
};
int main() {
  int n, r, b;
  while (cin >> n >> r >> b) {
    Search s;
    s.root = r;
    s.run(n, b);
  }
}
