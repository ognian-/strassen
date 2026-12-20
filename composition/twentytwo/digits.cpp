// The quotient has 21 coordinates, exactly as in XIX.
#define FIVE_DIGITS
#include "../nineteen/digits.cpp"
#include <unordered_map>

int main() {
  int n, count;
  unsigned f;
  cin >> n >> f;
  vector<Rows> g(n);
  for (auto &row : g) {
    cin >> count;
    row.resize(count);
    for (auto &v : row)
      for (int j = 0, t; j < 21; ++j) {
        cin >> t;
        v[j] = t;
      }
  }
  vector<int> selected(40);
  for (int &i : selected)
    cin >> i;
  unordered_map<uint64_t, unsigned char> table;
  table.reserve(1100000);
  auto check = [&](array<int, 6> w) {
    int best = 4;
    for (int drop = 0; drop < 6; drop++) {
      int k = 0, t[5];
      uint64_t code = 0;
      for (int j = 0; j < 6; j++)
        if (drop != j) {
          t[k++] = w[j];
          code = code * n + w[j];
        }
      auto [pos, fresh] = table.emplace(code, 0);
      if (fresh)
        pos->second = arrival(g[t[0]], g[t[1]], g[t[2]], f, g[t[3]], g[t[4]]);
      best = min(best, int(pos->second));
    }
    int val = best;
    if (best > 1) {
      Rows pair = g[w[0]];
      pair.insert(pair.end(), g[w[1]].begin(), g[w[1]].end());
      val = arrival(pair, g[w[2]], g[w[3]], f, g[w[4]], g[w[5]]);
    }
    assert(val <= best);
    cout.put(char(4 * (best - 1) + val));
  };
  for (int a = 0; a < 35; a++)
    for (int b = a + 1; b < 36; b++)
      for (int c = b + 1; c < 37; c++)
        for (int d = c + 1; d < 38; d++)
          for (int e = d + 1; e < 39; e++)
            for (int j = e + 1; j < 40; j++)
              check({selected[a], selected[b], selected[c], selected[d],
                     selected[e], selected[j]});
  cin >> count;
  while (count--) {
    array<int, 6> w;
    for (int &i : w)
      cin >> i;
    check(w);
  }
}
