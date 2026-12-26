#include "_xorcost.hpp"
void ingest() {
  int n;
  cin >> n >> v;
  cases = n * 13;
  read_target();
  tests.reserve(5400000);
  for (row = 0; row < n; row++) {
    int r, tag, g, k;
    cin >> r >> tag >> g >> k;
    assert(r == row);
    array<int, 13> x;
    array<Pair, 13> legs;
    for (int i = 0; i < 13; i++)
      cin >> x[i] >> legs[i][0] >> legs[i][1];
    vector<tuple<int, Pair>> choices;
    map<array<Pair, 2>, vector<tuple<int, Pair>>> twice;
    for (int j = 0; j < g; j++) {
      int h, a, b;
      cin >> h >> a >> b;
      choices.push_back({h, {a, b}});
    }
    auto first = [&](int h, int j, int w, int x) {
      return (h >> j & 1) * x ^ ((w >> j & 1) * v);
    };
    for (int l = 0; l < k; l++) {
      int w;
      cin >> w;
      Base pairs;
      for (auto &[a, b] : pairs)
        cin >> a >> b;
      // One projected zero, lifted from a rank-one coset.
      for (auto [h, u] : choices) {
        for (int s = h; s; s &= s - 1) {
          int j = __builtin_ctz(s);
          int y = x[j] ^ ((w >> j & 1) * v);
          T t;
          for (int i = 0; i < 13; i++) {
            if (i == j)
              t[i] = code(y, u);
            else
              t[i] = code(x[i] ^ first(h, i, w, y), legs[i]);
          }
          for (int i = 0; i < 3; i++)
            t[13 + i] = code(v, pairs[i]);
          note(t, 13 * row + j, 0, h == (1 << j));
        }
      }
      for (int i = 0; i < 3; i++) {
        // Two alternative triples have two columns in common.
        array<Pair, 2> keep;
        int a = 0;
        for (int m = 0; m < 3; m++)
          if (m != i)
            keep[a++] = pairs[m];
        auto &group = twice[keep];
        for (auto [z, u] : group) {
          int h = w ^ z;
          for (int s = h; s; s &= s - 1) {
            int j = __builtin_ctz(s), p = w >> j & 1;
            T t;
            for (int i = 0; i < 13; i++) {
              if (i != j)
                t[i] = code(x[i] ^ first(h, i, p ? z : w, x[j]), legs[i]);
            }
            t[j] = code(x[j] ^ v, p ? u : pairs[i]);
            t[13] = code(x[j], p ? pairs[i] : u);
            for (int m = 0; m < 2; m++)
              t[14 + m] = code(v, keep[m]);
            note(t, 13 * row + j, 1, false);
          }
        }
        group.push_back({w, pairs[i]});
      }
    }
    assert(cin.good());
  }
}
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  ingest();
  sort(tests.begin(), tests.end());
  vector<vector<int>> peers(cases + cases / 13);
  vector<int> rank(tests.size()), heads;
  for (int i = 0; i < int(tests.size()); i++) {
    auto &t = tests[i];
    if (!i || tests[i - 1].word != t.word)
      heads.push_back(i);
    else
      assert(tests[i - 1].group != t.group);
    rank[i] = heads.size() - 1;
    peers[t.group].push_back(i);
    if (t.old && t.group % 13 == 0)
      peers[cases + t.group / 13].push_back(i);
  }
  price(peers);
  set<int> witnesses;
  // Count each array just once at a global score, even if it admits
  // many releases. Track the number of charts supporting it.
  map<Code, int> freq;
  map<pair<int, int>, int> scores;
  Code best = {999, 999, 999};
  for (auto &t : tests)
    for (int l = 0; l < 3; l++)
      best[l] = min(best[l], val(t)[l]);
  cout << "D " << tests.size() << " " << heads.size() << " " << fees.size();
  print(best);
  cout << "\n";
  for (int j = 0; j < int(heads.size()); j++) {
    auto &w = tests[heads[j]];
    Code seen = {};
    for (int i = heads[j]; i < int(tests.size()) && rank[i] == j; i++) {
      auto &t = tests[i];
      seen[t.old ? 0 : 1 + t.family]++;
    }
    freq[seen]++;
    scores[{w.raw, w.disjoint()}]++;
    if (w.raw == best[0] || w.disjoint() == best[1] || w.bound() == best[2]) {
      cout << "G " << j;
      print(seen);
      cout << "\n";
      witnesses.insert(j);
    }
  }
  for (auto [u, n] : freq) {
    cout << "M";
    print(u);
    cout << " " << n << "\n";
  }
  for (auto [u, n] : scores)
    cout << "P " << u.first << " " << u.second << " " << n << "\n";
  for (int j = 0; j < int(peers.size()); j++) {
    const auto &P = peers[j];
    Code totals = {}, price = {999, 999, 999}, pick = {-1, -1, -1};
    assert(!P.empty());
    for (int i : P) {
      const auto &t = tests[i];
      auto u = val(t);
      totals[t.old ? 0 : 1 + t.family]++;
      for (int l = 0; l < 3; l++)
        if (u[l] < price[l]) {
          price[l] = u[l];
          pick[l] = rank[i];
        }
    }
    // Count all ties including overlaps of the three objectives.
    int masks[8] = {};
    Code methods = {};
    for (int i : P) {
      const auto &t = tests[i];
      auto u = val(t);
      int k = 0;
      for (int l = 0; l < 3; l++)
        if (u[l] == price[l])
          k |= 1 << l;
      masks[k]++;
      if (k & 4) {
        assert(t.exact());
        ++methods[t.old ? 0 : 1 + t.family];
      }
    }
    cout << "L " << j;
    print(totals);
    print(price);
    print(pick);
    for (int x : pick)
      witnesses.insert(x);
    for (int i = 1; i < 8; i++)
      cout << " " << masks[i];
    print(methods);
    cout << "\n";
  }
  proofs(witnesses, heads);
}
