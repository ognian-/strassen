// Distinct cyclic profiles in the last two positions.
#define HETERO_WIRES
#include "../nineteen/wires.cpp"
vector<array<int, 3>> choices;
void scan(int n, int start, const Poly &p, long long L) {
  if (int(path.size()) < n - 2) {
    for (int i = start; i < int(fixedTypes.size()); i++) {
      auto [c, r] = fixedTypes[i];
      path.push_back(i);
      scan(n, i, extend(p, c, r), L * c);
      path.pop_back();
    }
    return;
  }
  ++tried;
  auto ceil = [](long long x, long long y) { return (x - 1) / y + 1; };
  long long D = 0;
  for (int k = 2; k < 2 * n; k++) {
    D += p[k - 2];
    if (p[k - 1] >= p[k - 2])
      continue;
    long long delta = p[k - 1] - p[k - 2],
              prior = p[k - 2] - (k > 2 ? p[k - 3] : 0);
    if (prior <= 0 && p[k] <= p[k - 1])
      continue;
    auto C = 18 * D + delta;
    for (auto [c, r, top] : choices) {
      auto diff = p[k] - p[k - 1] + (r - 1) * delta + (c - r) * prior;
      if (diff <= 0)
        continue;
      auto B = c * D + p[k - 1] - (c - r) * p[k - 2];
      auto A = 18 * B + diff;
      if (A <= c * C)
        continue;
      auto root = ceil(18 * c * L, A);
      if (Z(root) * B >= Z(c) * L || Z(root) * C >= 18 * Z(L))
        continue;
      for (int x = 1; x <= 9; x++)
        for (int y = 1; y <= top; y++) {
          auto s = max(
              max(root, ceil((18 + x) * c * L, A + x * B)),
              max(ceil(18 * (c + y) * L, A + y * C),
                  ceil((18 + x) * (c + y) * L, A + x * B + y * C + x * y * D)));
          if (Z(L) * (18 * c + x * c + 18 * y) > Z(s) * (A + x * B + y * C) &&
              winner.empty()) {
            winner = {k, x, c, r, y};
            winner.insert(winner.end(), path.begin(), path.end());
          }
        }
    }
  }
}
int main() {
  int c, r, t;
  while (cin >> c >> r >> t)
    if (t)
      choices.push_back({c, r, t});
    else
      fixedTypes.emplace_back(c, r);
  for (int n = 2; n <= 12; n++) {
    int m = n == 2 ? 1 : fixedTypes.size();
    vector<long long> counts(m);
    vector<vector<int>> hits(m);
    atomic<int> task{0};
    vector<thread> pool;
    for (int h = 0; h < 7; h++)
      pool.emplace_back([&] {
        while (true) {
          int i = task++;
          if (i >= m)
            return;
          tried = 0;
          winner.clear();
          path.clear();
          if (n == 2)
            scan(n, 0, Poly{1}, 1);
          else {
            auto [c, r] = fixedTypes[i];
            path.push_back(i);
            scan(n, i, extend(Poly{1}, c, r), c);
          }
          counts[i] = tried;
          hits[i] = winner;
        }
      });
    for (auto &t : pool)
      t.join();
    long long total = 0;
    for (auto v : counts)
      total += v;
    cout << n << " " << total;
    bool found = false;
    for (auto &v : hits)
      if (!v.empty()) {
        for (auto x : v)
          cout << " " << x;
        found = true;
        break;
      }
    cout << "\n" << flush;
    if (found)
      break;
  }
}
