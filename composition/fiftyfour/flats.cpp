// Exhaust every flat of relative dimension three. Enumerate hyperplanes
// independently of the direct-sum expansion that produces actual circuits.
#include "_xorcost.hpp"

struct Basis {
  int U[16] = {};
  void put(int x) {
    while (x) {
      auto &y = U[__builtin_ctz(x)];
      if (!y) {
        y = x;
        return;
      }
      x ^= y;
    }
  }
  bool has(int x) const {
    while (x) {
      auto y = U[__builtin_ctz(x)];
      if (!y)
        return false;
      x ^= y;
    }
    return true;
  }
};

void ingest() {
  int total;
  cin >> total;
  read_target();
  tests.reserve(900000);
  for (int u = 0; u < total; u++) {
    int tag, n, d;
    cin >> tag >> n >> d;
    int X[16];
    for (int &x : X)
      cin >> x;
    int required[9] = {};
    for (int i = 0; i < 16; i++)
      for (int j = 0; j < 9; j++)
        if (X[i] >> j & 1)
          required[j] |= 1 << i;
    vector<int> coeff(n);
    for (int &x : coeff)
      cin >> x;
    // Gray order visits every functional and maintains the XOR of
    // coefficients on the physical slices selected by that functional.
    int count = 0, current = 0;
    int hits[9] = {};
    for (int a = 1; a < 65536; a++) {
      current ^= X[__builtin_ctz(a)];
      if (current)
        continue;
      int h = a ^ (a >> 1);
      ++count;
      Basis B;
      for (int f : coeff)
        if (!__builtin_parity(f & h))
          B.put(f);
      int missing = 0;
      for (int x : required)
        missing += !B.has(x);
      assert(missing);
      hits[missing - 1]++;
    }
    assert(count == 255);
    cout << "H " << tag << " " << n;
    print(hits);
    cout << "\n";
    vector<vector<vector<pair<int, int>>>> options(d);
    for (auto &O : options) {
      int size, k;
      cin >> size >> k;
      O.resize(k);
      for (auto &M : O) {
        M.resize(size);
        for (auto &q : M) {
          int c, x, y, z;
          cin >> c >> x >> y >> z;
          q = {c, code(x, {y, z})};
        }
      }
    }
    assert(cin.good());
    T word;
    auto visit = [&](auto &call, int pos, int idx, int oldCount) -> void {
      if (pos == d) {
        assert(idx == 16 && oldCount <= 13);
        note(word, 16 * tag + (13 - oldCount), 0, false);
        return;
      }
      for (const auto &O : options[pos]) {
        int k = idx, l = oldCount;
        for (auto [c, x] : O) {
          word[k++] = x;
          l += c < 8192;
        }
        call(call, pos + 1, k, l);
      }
    };
    visit(visit, 0, 0, 0);
  }
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  ingest();
  sort(tests.begin(), tests.end());
  vector<int> heads, rank(tests.size());
  vector<vector<int>> peers(7 * 16);
  for (int i = 0; i < int(tests.size()); i++) {
    auto &t = tests[i];
    if (!i || tests[i - 1].word != t.word)
      heads.push_back(i);
    else
      assert(tests[i - 1].group / 16 != t.group / 16);
    rank[i] = heads.size() - 1;
    peers[t.group].push_back(i);
  }
  price(peers);
  cout << "D " << tests.size() << " " << heads.size() << " " << fees.size()
       << "\n";
  map<pair<int, int>, int> uses;
  map<int, int> global;
  for (int j = 0; j < int(heads.size()); j++) {
    int closest = 99, mask = 0;
    for (int i = heads[j]; i < int(tests.size()) && rank[i] == j; i++) {
      closest = min(closest, tests[i].group % 16);
      mask |= 1 << (tests[i].group / 16);
    }
    uses[{closest, mask}]++;
    global[closest]++;
  }
  for (auto [r, c] : global)
    cout << "B " << r << " " << c << "\n";
  for (auto [key, n] : uses)
    cout << "M " << key.first << " " << key.second << " " << n << "\n";
  set<int> witnesses;
  for (int j = 0; j < int(peers.size()); j++) {
    auto &P = peers[j];
    if (P.empty())
      continue;
    Code best = {999, 999, 999}, pick = {-1, -1, -1}, ties = {};
    for (int i : P) {
      Code u = val(tests[i]);
      for (int k = 0; k < 3; k++) {
        if (u[k] < best[k]) {
          pick[k] = rank[i];
          best[k] = u[k];
          ties[k] = 0;
        }
        if (u[k] == best[k])
          ++ties[k];
      }
    }
    for (int i : P)
      if (tests[i].bound() == best[2])
        assert(tests[i].exact());
    cout << "L " << j / 16 << " " << j % 16 << " " << P.size();
    print(best);
    print(ties);
    print(pick);
    cout << "\n";
    for (int x : pick)
      witnesses.insert(x);
  }
  proofs(witnesses, heads);
}
