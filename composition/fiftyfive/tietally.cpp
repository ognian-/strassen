#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int nodes, s;
  cin >> nodes >> s;
  vector<int> roots(s);
  for (int &i : roots)
    cin >> i;
  vector<vector<pair<int, int>>> graph(nodes);
  for (auto &row : graph) {
    int q;
    cin >> q;
    while (q--) {
      int i, v;
      cin >> i >> v;
      row.emplace_back(i, v);
    }
  }
  assert(cin);
  array<int, 67> p{};
  for (int i = 0; i < 67; i++)
    p[i] = i;
  using Order = array<int, 10>;
  Order old = {50, 51, 52, 54, 56, 57, 58, 60, 62, 63}, current = old;
  vector<int> value(nodes);
  map<string, pair<int, Order>> signatures;
  string v(s, 0);
  do {
    for (int i = 0; i < 10; i++)
      p[old[i]] = current[i];
    int h = 0;
    for (auto &row : graph) {
      int w = 100, y = -1;
      for (auto [i, z] : row)
        if (p[i] < w) {
          w = p[i];
          y = z;
        }
      value[h++] = y >= 1000 ? value[y - 1000] : y;
    }
    for (int i = 0; i < s; i++) {
      int t = value[roots[i] - 1000];
      assert(0 <= t && t <= 8);
      v[i] = char(t);
    }
    auto &key = signatures[v];
    if (!key.first++)
      key.second = current;
  } while (next_permutation(current.begin(), current.end()));
  for (auto &[key, pair] : signatures) {
    cout << pair.first;
    for (int i : pair.second)
      cout << ' ' << i;
    for (char a : key)
      cout << ' ' << int(a);
    cout << '\n';
  }
}
