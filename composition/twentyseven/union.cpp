// Static and conditioned coloring obstructions for a controller with
// potentially different states for the same physical history endpoint.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_main
#include "../twentyfive/union.cpp"
#undef main
#pragma GCC diagnostic pop
#include <set>
#include <tuple>
using Edges = vector<U>;
namespace {
int pop(U n) { return __builtin_popcountll(n); }
int pick(U n) { return __builtin_ctzll(n); }
struct Coloring {
  const Edges &g;
  int limit;
  array<U, 64> colors{};
  bool search(U live, int used) {
    if (!live)
      return true;
    int best = -1, k = -1;
    U ban = 0;
    for (U pool = live; pool; pool &= pool - 1) {
      int i = pick(pool);
      U seen = 0;
      for (int j = 0; j < used; j++)
        if (g[i] & colors[j])
          seen |= U(1) << j;
      int score = 64 * pop(seen) + pop(g[i] & live);
      if (score > best) {
        best = score;
        k = i;
        ban = seen;
      }
    }
    for (int c = 0; c <= used && c < limit; c++)
      if (!(ban >> c & 1)) {
        colors[c] |= U(1) << k;
        if (search(live ^ (U(1) << k), max(used, c + 1)))
          return true;
        colors[c] ^= U(1) << k;
      }
    return false;
  }
  bool possible() {
    assert(g.size() < 64);
    U live = (U(1) << g.size()) - 1;
    for (int i = 0; i < int(g.size()); i++)
      for (U pool = live ^ (U(1) << i); pool; pool &= pool - 1) {
        int j = pick(pool);
        if (!(g[i] & live & ~g[j])) {
          live ^= U(1) << i;
          break;
        }
      }
    return search(live, 0);
  }
};
bool supports(const Edges &g, int cap) { return Coloring{g, cap}.possible(); }
struct MaskBlock {
  int owner, budget;
  vector<int> states;
};
struct Claim {
  int x, ancestor;
  vector<int> resources;
};
struct Engine {
  using Matrix = array<int, P>;
  vector<Rows> h;
  vector<array<int, 4>> fields;
  vector<int> unit, roots, all;
  vector<MaskBlock> blocks;
  map<int, Matrix> computed;
  long long probes = 0, sets = 0;
  vector<Claim> proof;
  bool clash(int x, int y) const { return h[x][y / 64] >> (y % 64) & 1; }
  Matrix graph2(int x, int y) {
    int id = x * N + y;
    auto r = computed.find(id);
    if (r != computed.end())
      return r->second;
    Matrix out{};
    if (clash(x, y))
      out.fill((1 << P) - 1);
    else {
      int u = (N - 1) ^ (x & y);
      probes += 1 << bitcount(u);
      for (int t = u;; t = (t - 1) & u) {
        for (int j = 0; j < 4; j++) {
          int right = fields[y | t][j ^ 1];
          if (right)
            for (int left = fields[x | t][j]; left; left &= left - 1)
              out[pick(left)] |= right;
        }
        if (!t)
          break;
      }
    }
    return computed[id] = out;
  }
  Edges join(const vector<int> &positions) {
    int n = positions.size();
    Edges v(n * P);
    for (int i = 0; i < n; i++)
      for (int j = 0; j < n; j++) {
        auto m = graph2(positions[i], positions[j]);
        for (int k = 0; k < P; k++)
          v[i * P + k] |= U(m[k]) << (P * j);
      }
    return v;
  }
  static void append(Edges &g, U neighbors) {
    int n = g.size();
    for (U p = neighbors; p; p &= p - 1)
      g[pick(p)] |= U(1) << n;
    g.push_back(neighbors);
  }
  void load(const Rules &a) {
    h = incompatible(a);
    fields.resize(N);
    for (int x = 0; x < N; x++)
      for (int j = 0; j < 4; j++)
        for (int i = 0; i < P; i++)
          if ((j & 1 ? a[x].two : a[x].one) >> (2 * i + j / 2) & 1)
            fields[x][j] |= 1 << i;
    int n;
    cin >> n;
    unit.assign(N, -1);
    for (int i = 0; i < n; i++) {
      int y, b, z;
      cin >> y >> b >> z;
      vector<int> v = {y};
      if (z >= 0)
        v.push_back(z);
      for (int w : v) {
        unit[w] = i;
        all.push_back(w);
      }
      roots.push_back(y);
      blocks.push_back({y, b, v});
    }
    for (int x : all)
      for (int y : all)
        if (unit[x] != unit[y])
          assert(clash(x, y));
    for (auto &b : blocks) {
      auto g = join(b.states);
      assert(!supports(g, b.budget - 1));
      if (!supports(g, b.budget))
        proof.push_back({b.owner, -1, {b.owner}});
    }
  }
  void analyze(int x) {
    // Include both old masks of an already weighted block whenever one
    // of them might own a state at x.
    vector<int> eligible, candidates, units;
    for (int y : all)
      if (!clash(x, y)) {
        int j = unit[y];
        if (units.empty() || units.back() != j)
          units.push_back(j);
        if (units.size() > 2)
          return;
      }
    int cap = 0;
    for (int i : units) {
      auto &b = blocks[i];
      cap += b.budget;
      candidates.insert(candidates.end(), b.states.begin(), b.states.end());
      eligible.push_back(b.owner);
    }
    if (!eligible.size())
      throw runtime_error("uncovered");
    if (unit[x] < 0) {
      ++sets;
      candidates.push_back(x);
      if (!supports(join(candidates), cap)) {
        proof.push_back({x, -1, eligible});
        return;
      }
      candidates.pop_back();
    }
    auto actual = graph2(x, x);
    U cross[P] = {};
    for (int j = 0; j < int(candidates.size()); j++) {
      auto rows = graph2(x, candidates[j]);
      for (int i = 0; i < P; i++)
        cross[i] |= U(rows[i]) << (P * j);
    }
    Edges base = join(candidates);
    map<U, bool> ok;
    Matrix extra{};
    bool changed = false;
    for (int i = 0; i < P; i++)
      for (int j = 0; j < i; j++) {
        if (actual[i] >> j & 1)
          continue;
        auto s = cross[i] | cross[j];
        if (!ok.count(s)) {
          auto g = base;
          append(g, s);
          ok[s] = supports(g, cap);
          sets++;
        }
        if (!ok[s]) {
          extra[i] |= 1 << j;
          extra[j] |= 1 << i;
          changed = true;
        }
      }
    if (!changed)
      return;
    for (int m = x;; m = (m - 1) & x) {
      if (unit[m] >= 0) {
        auto &b = blocks[unit[m]];
        auto g = join(b.states);
        int shift = m == b.owner ? 0 : P;
        for (int i = 0; i < P; i++)
          g[i + shift] |= U(extra[i]) << shift;
        ++sets;
        if (!supports(g, b.budget)) {
          auto use = eligible;
          if (find(use.begin(), use.end(), b.owner) == use.end())
            use.push_back(b.owner);
          proof.push_back({x, m, use});
        }
      }
      if (!m)
        break;
    }
  }
  void report(int j) {
    int n0 = 0, n1 = 0;
    set<int> affected;
    for (auto &p : proof) {
      if (p.ancestor < 0)
        n0++;
      else
        n1++;
      affected.insert(p.x);
    }
    vector<int> best;
    for (int seed = 0; seed < 128; seed++) {
      vector<int> order(proof.size()), chosen;
      vector<bool> spent(N);
      iota(order.begin(), order.end(), 0);
      if (seed)
        sort(order.begin(), order.end(), [&](int a, int b) {
          auto &p = proof[a];
          auto &q = proof[b];
          if (seed % 2 && p.resources.size() != q.resources.size())
            return p.resources.size() < q.resources.size();
          return shuffled(a, seed) < shuffled(b, seed);
        });
      for (int i : order) {
        auto &p = proof[i];
        if (any_of(p.resources.begin(), p.resources.end(),
                   [&](int y) { return spent[y]; }))
          continue;
        if (any_of(chosen.begin(), chosen.end(),
                   [&](int k) { return !clash(p.x, proof[k].x); }))
          continue;
        for (int y : p.resources)
          spent[y] = true;
        chosen.push_back(i);
      }
      if (chosen.size() > best.size())
        best = chosen;
    }
    cout << j << " " << probes << " " << sets << " " << n0 << " " << n1 << " "
         << affected.size() << " " << best.size() << "\n";
    for (int i : best) {
      auto &p = proof[i];
      cout << p.x << " " << p.ancestor;
      for (int y : p.resources)
        cout << " " << y;
      cout << "\n";
    }
  }
};
} // namespace
#include "union_extra.hpp"
int main() {
  Charts charts;
  int tests;
  cin >> tests;
  while (tests--) {
    int j;
    cin >> j;
    auto g = charts.read(j);
    Rules a(N);
    for (int m = 0; m < N; m++)
      for (int i = 0; i < P; i++)
        for (int d = 0; d < 2; d++) {
          auto x = abs(g[m | A][2 * i][d]), y = abs(g[m | B][2 * i][d]);
          int bit = 1 << (2 * i + d);
          if (x < y)
            a[m].one |= bit;
          if (x > y)
            a[m].two |= bit;
        }
    Engine e;
    e.load(a);
    for (int m = 0; m < N; m++) {
      if (e.probes > 2000000000)
        throw runtime_error("prefix");
      e.analyze(m);
    }
    e.report(j);
    if (j == 8)
      eight(e);
    Overlay(a).optimize();
    for (auto r : a)
      cout << r.one << " " << r.two << " ";
    cout << e.probes << "\n";
  }
}
