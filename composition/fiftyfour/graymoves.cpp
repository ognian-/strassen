// An additive step on a reflected four-cycle always changes the same
// number of Gray cells. Exhaust the jointly queried part of the graph.
#include <algorithm>
#include <bit>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

constexpr int L = 11;
const string alphabet = "bdefhkomail";
struct Key {
  int date, n;
  vector<int> p;
};
vector<Key> keys[L];
int color[L], cost[64], plusa[64][64], cnt[4][64], ord[64];
long long calls[L + 1];

void search(int q) {
  calls[q]++;
  if (q == L)
    return;
  const auto &K = keys[q];
  struct Test {
    int date, code, flips, n;
  };
  Test tests[200];
  int Y = 0;
  for (auto &k : K) {
    int a = 0, c = 0;
    for (int i : k.p) {
      a = plusa[a][color[i]];
      c += cost[color[i]];
    }
    tests[Y++] = {k.date, a, c, k.n};
  }
  for (int z = 0; z < (q < 6 ? 7 : 64); z++) {
    int t = ord[z], d = cost[t];
    if (q < 6 && find(color, color + q, t) != color + q)
      continue;
    int y = 0;
    for (; y < Y; y++) {
      auto [date, a, f, n] = tests[y];
      int &c = cnt[date][plusa[a][t]];
      if (c + n > 2 || ((f + d > 3) && c + n > 1))
        break;
      // A singleton that has spent more than three flips must stay alone.
      c += f + d > 3 ? 3 : n;
    }
    if (y == Y) {
      color[q] = t;
      search(q + 1);
    }
    while (y--) {
      auto [date, a, f, n] = tests[y];
      cnt[date][plusa[a][t]] -= f + d > 3 ? 3 : n;
    }
  }
}

int main() {
  map<string, int> count;
  string s;
  while (cin >> s)
    count[s]++;
  for (auto &[s, n] : count) {
    vector<int> a;
    for (char c : s) {
      if (alphabet.find(c) == string::npos || s.size() > 3)
        return 1;
      a.push_back(alphabet.find(c));
    }
    sort(a.begin(), a.end());
    int m = a.back();
    a.pop_back();
    keys[m].push_back({int(s.size()), n, a});
  }
  for (int r = 0; r <= 3; r++) {
    fill(calls, calls + L + 1, 0);
    for (int a = 0; a < 64; a++) {
      ord[a] = a;
      int g = 0;
      for (int i = 0; i < r; i++)
        g |= 1 << (2 * i);
      cost[a] = popcount(unsigned(a ^ ((a >> 1) & g)));
      for (int b = 0; b < 64; b++)
        plusa[a][b] = a ^ b ^ ((a & b & g) << 1);
    }
    stable_sort(ord, ord + 64, [](int a, int b) { return cost[a] < cost[b]; });
    search(0);
    for (auto t : calls)
      cout << t << " ";
    cout << endl;
  }
}
