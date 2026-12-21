// Signed base 64 packs all 16 columns. Each wire has norm at most
// 32 here. Equality to a target is rechecked on unpacked columns.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = __int128;
using Pair = array<int, 2>;
Z col[26];
Z val(int a) { return a > 0 ? col[a] : -col[-a]; }
vector<Pair> pairs(int n) {
  vector<Pair> v;
  for (int i = 1; i < n; i++)
    for (int j = i; j < n; j++)
      for (int a : {i, -i})
        for (int b : {j, -j})
          v.push_back({a, b});
  return v;
}
Z sum(Pair p) { return val(p[0]) + val(p[1]); }
int main() {
  int r;
  while (cin >> r) {
    int s = r + 2, t = r + 3;
    for (int i = 1; i <= r + 5; i++) {
      col[i] = 0;
      for (int j = 0, x; j < 16; j++) {
        cin >> x;
        col[i] += Z(x) * (Z(1) << (6 * j));
      }
    }
    auto start = pairs(r), second = pairs(r + 1), gates = pairs(s);
    vector<Pair> menu[3];
    for (int i = 0; i < 3; i++)
      menu[i] = pairs(t + i);
    // A shared gate read by two children equals ±target ±one earlier wire
    // on both of those children (or half of the target).
    for (auto a : start) {
      col[r] = sum(a);
      for (auto b : second) {
        col[r + 1] = sum(b);
        vector<Z> need[3];
        for (int i = 0; i < 3; i++) {
          Z z = col[t + i];
          for (int j = 1; j < t + i; j++)
            if (j != s) {
              need[i].push_back(z + col[j]);
              need[i].push_back(z - col[j]);
            }
          if (z % 2 == 0)
            need[i].push_back(z / 2);
        }
        vector<Z> both;
        for (int i = 0; i < 2; i++)
          for (Z x : need[i])
            for (int j = i + 1; j < 3; j++)
              for (Z y : need[j])
                if (x == y || x == -y) {
                  both.push_back(x);
                  both.push_back(-x);
                  break;
                }
        if (both.empty())
          continue;
        sort(both.begin(), both.end());
        both.erase(unique(both.begin(), both.end()), both.end());
        for (auto g : gates) {
          col[s] = sum(g);
          if (!binary_search(both.begin(), both.end(), col[s]))
            continue;
          vector<Pair> keep[3];
          for (int i = 0; i < 3; i++) {
            for (auto z : menu[i])
              if (sum(z) == col[t + i])
                keep[i].push_back(z);
            if (keep[i].empty())
              break;
          }
          for (auto x : keep[0])
            for (auto y : keep[1])
              for (auto z : keep[2]) {
                auto has = [](Pair p, int k) {
                  return abs(p[0]) == k || abs(p[1]) == k;
                };
                if (has(x, s) + has(y, s) + has(z, s) < 2)
                  continue;
                if (!(has(b, r) || has(g, r) || has(x, r) || has(y, r) ||
                      has(z, r)))
                  continue;
                if (!(has(g, r + 1) || has(x, r + 1) || has(y, r + 1) ||
                      has(z, r + 1)))
                  continue;
                for (auto p : {a, b, g, x, y, z})
                  cout << p[0] << " " << p[1] << " ";
                cout << '\n';
              }
        }
      }
    }
  }
}
