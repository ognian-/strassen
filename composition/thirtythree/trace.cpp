// Union of attainable Fitch root states under arbitrary binary bracketing.
// Identical child menus are interchangeable in this relaxation of the bans.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using U = unsigned;
U join(U a, U b) {
  U c = a & b;
  U hit = (c | (c >> 1) | (c >> 2) | (c >> 3)) & 0x11111111u;
  return c | ((a | b) & ~(15 * hit));
}
int main() {
  int n;
  cin >> n;
  map<vector<U>, int> counts;
  for (int i = 0; i < n; ++i) {
    int m;
    cin >> m;
    vector<U> col(m);
    for (U &v : col)
      cin >> v;
    counts[col]++;
  }
  int size = 1;
  vector<int> step, radix;
  vector<vector<U>> single;
  for (auto [v, k] : counts) {
    single.push_back(v);
    step.push_back(size);
    radix.push_back(k + 1);
    size *= k + 1;
  }
  vector<vector<U>> data(size);
  for (int i = 0; i < int(step.size()); ++i)
    data[step[i]] = single[i];
  vector<int> halves;
  long long pairs = 0;
  for (int h = 1; h < size; h++) {
    if (!data[h].empty())
      continue;
    halves = {0};
    for (int i = 0; i < int(step.size()); i++) {
      int r = h / step[i] % radix[i], l = halves.size();
      for (int k = 1; k <= r; k++)
        for (int j = 0; j < l; j++)
          halves.push_back(halves[j] + k * step[i]);
    }
    set<U> hits;
    for (int a : halves)
      if (a && a <= h - a) {
        for (U x : data[a])
          for (U y : data[h - a]) {
            hits.insert(join(x, y));
            pairs++;
          }
      }
    data[h].assign(hits.begin(), hits.end());
  }
  auto visit = [&](auto &self, int h, U target) -> void {
    for (int i = 0; i < int(step.size()); i++)
      if (h == step[i]) {
        cout << " " << target;
        return;
      }
    for (int a = 1; a <= h - a; a++) {
      bool fits = true;
      for (int i = 0; i < int(step.size()); i++)
        if (a / step[i] % radix[i] > h / step[i] % radix[i])
          fits = false;
      if (!fits)
        continue;
      for (U x : data[a])
        for (U y : data[h - a])
          if (join(x, y) == target) {
            self(self, a, x);
            self(self, h - a, y);
            cout << " 0";
            return;
          }
    }
    assert(false);
  };
  U v;
  while (cin >> v) {
    if (binary_search(data.back().begin(), data.back().end(), v)) {
      cout << v;
      visit(visit, size - 1, v);
      cout << endl;
    }
  }
}
