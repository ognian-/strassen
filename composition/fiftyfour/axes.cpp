// All reachable projected states for a necessary condition on two-axis
// insertions. Enlarge the graph by dropping the peak and the missing-input
// test. Keep the protected terms, signed debts, column exclusions and both
// forbidden operands.
#include "../fiftythree/loans.hpp"
#include <deque>
#include <unordered_map>

using namespace loans;

namespace {
struct Key {
  int a[9]{};
  int n, l;
  Key(const State &s) : n(s.n), l(s.n + s.m) {
    assert(l <= 9);
    copy_n(s.v, l, a);
  }
  bool operator==(const Key &q) const {
    return n == q.n && l == q.l && equal(a, a + l, q.a);
  }
  State state() const {
    State s;
    s.n = n;
    s.m = l - n;
    copy_n(a, l, s.v);
    return s;
  }
};
struct Hash {
  size_t operator()(const Key &k) const {
    uint64_t t = k.n + 1;
    for (int j = 0; j < k.l; j++)
      t = (t + k.a[j]) * 0x9e3779b97f4a7c15ull;
    return t ^ (t >> 33);
  }
};
} // namespace

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  setup();
  int u, v, target;
  cin >> target >> u >> v;
  // The branch iterator sees a permanently missing dummy input at position 0.
  seq[0] = {1, -1, 0, 0};
  int index, j, f, g;
  unordered_map<Key, int, Hash> A;
  int p = -1, q = -1, k = -1;
  while (cin >> index >> j >> f >> g) {
    if (j != k || p != f || q != g) {
      A.clear();
      p = f;
      q = g;
      k = j;
    }
    auto same = [&](int a) { return (a >> 7 * j & 127) == (u >> 7 * j & 127); };
    assert(target || same(v));
    State r;
    cin >> r.n >> r.m;
    assert(r.n + r.m <= 9);
    for (int i = 0; i < r.n + r.m; i++) {
      cin >> r.v[i];
      assert(same(r.v[i]));
    }
    assert(cin);
    if (A.count(r))
      continue;
    deque<const Key *> fr;
    fr.push_back(&A.emplace(r, 0).first->first);
    long long edges = 0, label = 0, size = 0;
    bool bad = false;
    int lo = 0, hi = 0;
    while (!fr.empty() && !bad) {
      auto t = fr.front();
      fr.pop_front();
      size++;
      int d = A.at(*t);
      State s = t->state();
      s.branches(true, [&](State &b, Move z) {
        int x = z.n == 2 ? z.a : z.b, y = z.n == 2 ? z.b : z.c;
        // A payment creating a forbidden or already indebted operand
        // cannot occur on a closed walk. See the nonnegative live
        // indicator argument in the proof.
        if (!same(x) || !same(y) || !same(z.c) || x == p || x == q || y == p ||
            y == q || s.owes(x) || s.owes(y))
          return;
        edges++;
        int hit = target ? (z.n == 2 ? z.c : z.a) == u && ((x ^ y) >> 14 & 127)
                         : (x == u && y == v) || (x == v && y == u);
        label += hit;
        int value = d + hit * (z.n == 2 ? 1 : -1);
        auto [it, ok] = A.emplace(b, value);
        if (ok)
          fr.push_back(&it->first);
        if (value != it->second)
          bad = true;
        lo = min(value, lo);
        hi = max(value, hi);
      });
    }
    if (bad) {
      // A conflicting potential in this relaxation makes the test
      // inconclusive, even when the cycle cannot lift to the full stock.
      cout << "conflict " << index << " " << j << "\n";
      return 0;
    }
    cout << "closed " << index << " " << j << " " << size << " " << edges << " "
         << label << " " << lo << " " << hi << "\n";
  }
  assert(cin.eof());
  cout << "done\n";
}
