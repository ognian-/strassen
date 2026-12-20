// Simultaneous six-class additions in the two matching 21-column quotients.
#define FIVE_DIGITS
#include "../nineteen/digits.cpp"
#include <unordered_map>
int main() {
  cin.tie(nullptr);
  ios_base::sync_with_stdio(false);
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
  unordered_map<uint64_t, unsigned char> table;
  table.reserve(2000000);
  auto check = [&](array<int, 6> w) {
    sort(w.begin(), w.end());
    int best = 4;
    for (int drop = 5; drop >= 0; drop--) {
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
  cin >> count;
  vector<int> extras(count);
  for (int &v : extras)
    cin >> v;
  cin >> count;
  array<int, 6> w{};
  while (count--) {
    int k;
    cin >> k;
    for (int i = 0; i < k; i++)
      cin >> w[i];
    if (k == 6)
      check(w);
    else
      for (int i = 0; i < (int)extras.size(); i++) {
        w[k] = extras[i];
        if (k == 5)
          check(w);
        else
          for (int j = i + 1; j < (int)extras.size(); j++) {
            w[k + 1] = extras[j];
            check(w);
          }
      }
  }
  cin >> count;
  while (count--) {
    for (int &i : w)
      cin >> i;
    check(w);
  }
}
