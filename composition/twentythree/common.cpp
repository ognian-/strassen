// Seek independent rows common to two projected systems, then fill either
// deficit.
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
constexpr long long P = 1000000007;
using Row = vector<pair<int, long long>>;
long long inverse(long long a) {
  long long z = 1;
  for (int k = P - 2; k; k >>= 1, a = a * a % P)
    if (k & 1)
      z = z * a % P;
  return z;
}
struct Reduced {
  vector<Row> basis;
  vector<long long> v;
  long long work = 0;
  void init(int m) {
    basis.resize(m);
    v.resize(m);
  }
  Row reduce(const Row &r) {
    int start = v.size();
    for (auto [j, x] : r) {
      v[j] = x;
      start = min(start, j);
    }
    Row out;
    for (int j = start; j < int(v.size()); j++) {
      auto a = v[j];
      if (!a)
        continue;
      if (basis[j].empty()) {
        auto y = inverse(a);
        for (int k = j; k < int(v.size()); k++)
          if (v[k]) {
            out.emplace_back(k, v[k] * y % P);
            v[k] = 0;
          }
        break;
      }
      work += basis[j].size();
      for (auto [k, b] : basis[j])
        v[k] = (v[k] + (P - a) * b) % P;
    }
    return out;
  }
};
int main() {
  int n;
  cin >> n;
  vector<Row> rows[2];
  map<int, int> ids;
  for (auto &tab : rows) {
    tab.resize(n);
    for (auto &r : tab) {
      int m;
      cin >> m;
      while (m--) {
        int k;
        long long x;
        cin >> k >> x;
        ids[k] = 0;
        r.emplace_back(k, (x % P + P) % P);
      }
    }
  }
  int top = 0;
  for (auto &a : ids)
    a.second = top++;
  for (auto &tab : rows)
    for (auto &r : tab)
      for (auto &p : r)
        p.first = ids.at(p.first);
  Reduced b[2];
  for (auto &z : b)
    z.init(top);
  vector<bool> seen(n, false);
  vector<int> chosen;
  for (int pass = 0; pass < 2; pass++) {
    for (int i = 0; i < n; i++)
      if (!seen[i]) {
        Row t[] = {b[0].reduce(rows[0][i]), b[1].reduce(rows[1][i])};
        int add = int(!t[0].empty()) + int(!t[1].empty());
        if (add < 2 - pass)
          continue;
        for (int j = 0; j < 2; j++)
          if (!t[j].empty()) {
            int k = t[j][0].first;
            b[j].basis[k] = move(t[j]);
          }
        chosen.push_back(i);
        seen[i] = true;
      }
    if (!pass)
      cout << chosen.size() << " ";
  }
  cout << b[0].work << " " << b[1].work;
  for (int i : chosen)
    cout << " " << i;
  cout << "\n";
}
