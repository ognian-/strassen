// Per-entrance necessary price at a real physical cut. Retain all signed
// operands.
#define main saved_free
#include "../fiftynine/_freecut.cpp"
#undef main
int main() {
  setup();
  int n;
  cin >> n;
  while (n--) {
    int a, b, w;
    cin >> a >> b >> w;
    fee.emplace(label(a, b), w);
  }
  State term;
  term.k = 16;
  term.n = 31;
  for (int i = 0; i < 31; i++)
    cin >> term.v[i];
  Distances ids;
  vector<State> V;
  vector<vector<pair<int, int>>> E;
  auto id = [&](State s) {
    int i = V.size();
    auto [it, ok] = ids.emplace(s, i);
    if (ok)
      V.push_back(s);
    return it->second;
  };
  int root = id(first);
  for (int j = 0; j < int(V.size()); j++) {
    E.emplace_back();
    auto s = V[j];
    if (s.k >= 5)
      continue;
    forward(s, [&](State t, int w) { E[j].push_back({id(t), w}); });
  }
  vector<vector<int>> D;
  for (int bias = 0; bias <= 2; bias++) {
    int c0 = cost(loan.a, loan.b, true) * bias + 2 - bias;
    vector<int> d(V.size(), 1000000);
    d[root] = c0;
    vector<vector<int>> Q(1000);
    Q[c0].push_back(root);
    for (int k = 0; k < 1000; k++)
      for (int h = 0; h < int(Q[k].size()); h++) {
        int j = Q[k][h];
        if (d[j] < k)
          continue;
        for (auto [i, w] : E[j]) {
          int t = k + w * bias + 2 - bias;
          if (t < d[i]) {
            d[i] = t;
            Q.at(t).push_back(i);
          }
        }
      }
    D.push_back(d);
  }
  // All journeys cut at the first state after executing call five.
  vector<int> all, high, cheap;
  for (int i = 0; i < int(V.size()); i++)
    if (V[i].k >= 5) {
      assert(V[i].k == 5);
      int val = D[2][i] / 2;
      all.push_back(i);
      (val >= 49 ? high : cheap).push_back(i);
      cout << "root " << i << " " << D[0][i] / 2 << " " << D[1][i] << " " << val
           << " " << V[i].m;
      for (int k = 0; k < V[i].n + V[i].m; k++)
        cout << " " << V[i].v[k];
      cout << endl;
    }
  assert(high.size() == 44 && cheap.size() == 59);
  auto test = [&](vector<int> pilots, int cap, bool fresh, int limit) {
    // Bit i marks arrivals from the i-th physical entrance.
    int goal = 6;
    assert(pilots.size() <= 64);
    int s = 0;
    uint64_t all = 0;
    vector<deque<pair<int, uint64_t>>> Q(cap + 1);
    for (int i : pilots)
      Q[fresh ? 0 : D[2][i] / 2].push_back({i, 1ull << s++});
    vector<uint64_t> seen(V.size(), 0);
    vector<int> out(pilots.size(), -1);
    int t = 0, last = -1;
    bool done = true;
    for (int k = 0; k <= cap; k++) {
      while (!Q[k].empty()) {
        auto [i, mask] = Q[k].front();
        Q[k].pop_front();
        mask &= ~(seen[i] | all);
        if (!mask)
          continue;
        seen[i] |= mask;
        if (V[i].k >= goal) {
          all |= mask;
          for (int j = 0; j < int(pilots.size()); j++)
            if (mask >> j & 1)
              out[j] = k;
          continue;
        }
        State z = V[i];
        forward(z, [&](State r, int w) {
          if (k + w > cap)
            return;
          int j = id(r);
          if (j >= int(seen.size()))
            seen.push_back(0);
          auto m = mask & ~seen[j];
          if (m)
            Q[k + w].push_back({j, m});
        });
        if (++t > limit) {
          done = false;
          break;
        }
      }
      if (!done)
        break;
      last = k;
    }
    vector<int> next;
    cout << "cut " << cap << " " << last << " " << V.size() << " " << t << " "
         << pilots.size() << endl;
    for (int i = 0; i < int(pilots.size()); i++) {
      int z = pilots[i], base = fresh ? D[2][z] / 2 : 0;
      cout << "price " << z << " " << (out[i] < 0 ? -1 : out[i] + base) << " "
           << base + last + 1 << endl;
      if (out[i] == -1)
        next.push_back(z);
    }
    return next;
  };
  test(cheap, 6, true, 300000);
  auto left = test(high, 59, false, 300000);
  assert(left.size() == 16);
  test(left, 61, false, 450000);
}
