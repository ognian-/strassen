// Joint truthful deadlines, with an explicit tree after certification.
#include "../fiftyfour/questions.hpp"
using B = Bits<5>;
struct S {
  B x, u;
  bool operator==(const S &) const = default;
};
struct Hash {
  size_t operator()(const B &a) const {
    uint64_t v = 0;
    for (auto k : a.a)
      v = (v ^ (k + (v >> 27))) * 0x9e3779b97f4a7c15ull;
    return v ^ (v >> 35);
  }
  size_t operator()(const S &a) const {
    return (*this)(a.x) + 7 * (*this)(a.u);
  }
};
struct Record {
  int low = 0, high = 64, k = -1;
};
struct Decision {
  int p, k, h;
};
struct Service {
  B all, accept[16], forced[16], yes[28], tracked;
  unsigned masks[320];
  unordered_map<B, Record, Hash> honest, limited;
  unordered_map<S, Record, Hash> game;
  int n, l, extra;
  long long calls = 0, limit;
  vector<array<int, 3>> tree;
  Service() {
    cin >> n >> l;
    for (int i = 0; i < n; ++i) {
      int r;
      cin >> r >> masks[i];
      all.set(i);
      for (int j = 0; j < 28; j++)
        if (r >> j & 1)
          yes[j].set(i);
      for (int j = 0; j < l; j++)
        if (masks[i] >> j & 1) {
          accept[j].set(i);
          if (popcount(masks[i]) == 1)
            forced[j].set(i);
        }
    }
  }
  int terminal(B x) {
    for (unsigned z = masks[x.first()]; z; z &= z - 1) {
      int i = countr_zero(z);
      if (!(x - accept[i]).any())
        return i;
    }
    return -1;
  }
  bool plain(B x, int t, bool relax) {
    if (relax && !(x & tracked).any())
      return true;
    if (terminal(x) >= 0)
      return true;
    if (!t)
      return false;
    int need = 0;
    if (l > 1 << t) {
      for (int j = 0; j < l; ++j)
        need += ((relax ? (x & tracked) : x) & forced[j]).any();
      if (need > 1 << t) {
        return false;
      }
    }
    auto &M = relax ? limited : honest;
    auto [it, unused] = M.try_emplace(x);
    auto &r = it->second;
    if (r.low > t)
      return false;
    if (r.high <= t)
      return true;
    if (M.size() > 1100000)
      throw 0;
    for (int k = 0; k < 28; k++) {
      B a = x - yes[k], b = x & yes[k];
      if (!a.any() || !b.any())
        continue;
      if (plain(a, t - 1, relax) && plain(b, t - 1, relax)) {
        r.high = t;
        r.k = k;
        return true;
      }
    }
    r.low = t + 1;
    return false;
  }
  bool ok(B x, B u, int t) {
    if (++calls > limit || game.size() > 310000)
      throw 0;
    bool relax = extra < 0;
    if (!u.any())
      return relax || plain(x, t + extra, false);
    if (relax && !(u & tracked).any())
      return true;
    if (terminal(x) >= 0)
      return true;
    if (!t)
      return false;
    if (t <= 4 && !plain(u, t - 1, relax))
      return false;
    auto [it, unused] = game.try_emplace(S{x, u});
    auto &r = it->second;
    if (r.low > t)
      return false;
    if (r.high <= t)
      return true;
    Decision order[28];
    int m = 0;
    for (int k = 0; k < 28; k++) {
      B y = x & yes[k], z = x - yes[k];
      if (!y.any() || !z.any())
        continue;
      int a = (y - u).size() + (y & u).size() * (t + 2);
      int b = (z - u).size() + (z & u).size() * (t + 2);
      order[m++] = {max(a, b), k, a >= b};
    }
    sort(order, order + m, [](const Decision &a, const Decision &b) {
      return a.p < b.p || (a.p == b.p && a.k < b.k);
    });
    for (int j = 0; j < m; ++j) {
      auto [p, k, h] = order[j];
      B a = x & yes[k], b = x - yes[k];
      if (!h)
        swap(a, b);
      if (ok(a | u, a & u, t - 1) && ok(b | u, b & u, t - 1)) {
        r.high = t;
        r.k = k;
        return true;
      }
    }
    r.low = t + 1;
    return false;
  }
  int emit(B x, B u, int t) {
    int v = tree.size();
    tree.push_back({});
    int i = terminal(x);
    if (i >= 0)
      tree[v] = {-1, i, 0};
    else {
      auto h = u.any() ? game.at(S{x, u}) : honest.at(x);
      assert(h.high <= t + (u.any() ? 0 : extra));
      B z = yes[h.k];
      int a = emit((x - z) | u, u - z, t - 1),
          b = emit((x & z) | u, u & z, t - 1);
      tree[v] = {h.k, a, b};
    }
    return v;
  }
  void solve() {
    int exempt, t;
    while (cin >> extra >> t >> exempt >> limit) {
      tracked = {};
      for (int i = 0; i < n; i++)
        if (!(masks[i] & exempt))
          tracked.set(i);
      limited.clear();
      honest.clear();
      game.clear();
      calls = 0;
      tree.clear();
      int win;
      try {
        win = ok(all, all, t);
      } catch (int) {
        win = -1;
      }
      if (win > 0 && extra >= 0)
        emit(all, all, t);
      cout << t << ' ' << extra << ' ' << exempt << ' ' << win << ' ' << calls
           << ' ' << game.size() << ' ' << honest.size() << ' '
           << limited.size() << ' ' << tree.size() << endl;
      for (auto q : tree)
        cout << q[0] << ' ' << q[1] << ' ' << q[2] << '\n';
    }
  }
};
int main() {
  Service g;
  g.solve();
}
