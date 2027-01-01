// Four disjoint pairs, with repetitions of the support allowed.
// Use the order of the four pairs to choose one meet-in-the-middle split.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Mask = unsigned __int128;
struct Half {
  uint64_t low;
  uint32_t high;
  uint16_t i, j;
};
struct Pair {
  int x, y;
  Mask mask;
};
Mask rows[910], cut[2][910], group[2];
Mask read() {
  uint64_t a, b;
  cin >> a >> b;
  return (Mask(b) << 64) | a;
}
bool accepts(const array<int, 8> &w, int bank) {
  int seen[256] = {};
  Mask chosen[7];
  for (int j = 0; j < 7; j++)
    chosen[j] = cut[bank][w[j]];
  for (int k = 0; k < 72; k++) {
    int key = (group[bank] >> k) & 1;
    for (int j = 0; j < 7; j++)
      key = 2 * key + int((chosen[j] >> k) & 1);
    if (seen[key]++)
      return false;
  }
  return true;
}
int main() {
  vector<Pair> pair;
  for (auto &g : group)
    g = read();
  for (int i = 0; i < 910; i++) {
    rows[i] = read();
    for (auto &c : cut)
      c[i] = read();
  }
  int x, y;
  while (cin >> x >> y)
    pair.push_back({x, y, rows[x] ^ rows[y]});
  assert(pair.size() == 5460);
  vector<Half> table;
  table.reserve(15000000);
  for (int i = 0; i < int(pair.size()); i++)
    for (int j = i + 1; j < int(pair.size()); j++) {
      Mask m = pair[i].mask ^ pair[j].mask;
      // Internal overlaps can never give eight distinct physical settings.
      if (pair[i].x == pair[j].x || pair[i].x == pair[j].y ||
          pair[i].y == pair[j].x || pair[i].y == pair[j].y)
        continue;
      table.push_back(
          {uint64_t(m), uint32_t(m >> 64), uint16_t(i), uint16_t(j)});
    }
  sort(table.begin(), table.end(), [](auto a, auto b) {
    if (a.low != b.low)
      return a.low < b.low;
    if (a.high != b.high)
      return a.high < b.high;
    return a.i < b.i;
  });
  long long tested = 0;
  for (size_t start = 0, end; start < table.size(); start = end) {
    end = start + 1;
    while (end < table.size() && table[end].low == table[start].low &&
           table[end].high == table[start].high)
      end++;
    for (size_t l = start; l < end; l++)
      for (size_t r = l + 1; r < end; r++) {
        auto p = table[l], q = table[r];
        if (p.j >= q.i)
          continue;
        auto a = pair[p.i], b = pair[p.j], c = pair[q.i], d = pair[q.j];
        array<int, 8> w = {a.x, a.y, b.x, b.y, c.x, c.y, d.x, d.y};
        auto v = w;
        sort(v.begin(), v.end());
        if (adjacent_find(v.begin(), v.end()) != v.end())
          continue;
        tested++;
        for (int bank = 0; bank < 2; bank++)
          if (accepts(w, bank)) {
            cout << bank;
            for (int z : v)
              cout << " " << z;
            cout << "\n";
          }
      }
  }
  cout << table.size() << " " << tested << "\n";
}
