// Complete first-depth search. Nonzero summands must be distinct and
// independent.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <unordered_map>
#include <vector>
using namespace std;
struct Basis {
  unsigned a[21] = {};
  bool add(unsigned x) {
    while (x) {
      auto &r = a[__builtin_ctz(x)];
      if (!r) {
        r = x;
        return true;
      }
      x ^= r;
    }
    return false;
  }
};
int main() {
  int n;
  unsigned t;
  cin >> n >> t;
  vector<vector<unsigned>> spaces(n);
  vector<unsigned> values;
  unordered_map<unsigned, vector<int>> groups;
  for (int i = 0; i < n; i++) {
    int m;
    cin >> m;
    spaces[i].resize(m);
    for (auto &x : spaces[i]) {
      cin >> x;
      if (!groups.count(x))
        values.push_back(x);
      groups[x].push_back(i);
    }
  }
  sort(values.begin(), values.end());
  unordered_map<unsigned, vector<array<unsigned, 3>>> records;
  for (unsigned x : values)
    for (unsigned y : values)
      if (x < y)
        for (unsigned z : values)
          if (y < z)
            records[x ^ y ^ z].push_back({x, y, z});
  set<array<int, 6>> winners;
  long long count = 0, independent = 0, assigned = 0;
  for (auto &[v, head] : records) {
    auto it = records.find(t ^ v);
    if (it == records.end())
      continue;
    for (auto [a, b, c] : head)
      for (auto [d, e, f] : it->second) {
        if (c >= d)
          continue;
        count++;
        unsigned vec[6] = {a, b, c, d, e, f};
        Basis basis;
        bool ok = true;
        for (unsigned x : vec)
          if (!basis.add(x)) {
            ok = false;
            break;
          }
        if (!ok)
          continue;
        independent++;
        // A replacement linear combination for any x kills minimality.
        array<int, 6> current;
        auto visit = [&](auto &again, int i) -> void {
          if (i == 6) {
            assigned++;
            auto y = current;
            sort(y.begin(), y.end());
            winners.insert(y);
            return;
          }
          for (int id : groups[vec[i]]) {
            current[i] = id;
            bool legal = true;
            for (int j = 0; j < 6 && legal; j++) {
              Basis s;
              for (int k = 0; k < 6; k++)
                if (k != j) {
                  if (k <= i) {
                    for (unsigned x : spaces[current[k]])
                      s.add(x);
                  } else
                    s.add(vec[k]);
                }
              if (!s.add(t))
                legal = false;
            }
            if (legal)
              again(again, i + 1);
          }
        };
        visit(visit, 0);
      }
  }
  cout << values.size() << " " << records.size() << " " << count << " "
       << independent << " " << assigned << "\n";
  for (auto &w : winners) {
    for (int i : w)
      cout << i << " ";
    cout << "\n";
  }
}
