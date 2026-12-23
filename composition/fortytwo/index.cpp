// An edge can disappear only when its whole fibre has a constant
// value. Solve both signed systems simultaneously for each product pair.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U = uint64_t;
struct Set {
  U v[3]{};
  void set(int j) { v[j >> 6] |= 1ULL << (j & 63); }
  Set operator^(Set b) const {
    for (int i = 0; i < 3; i++)
      b.v[i] ^= v[i];
    return b;
  }
  Set minus(Set b) const {
    for (int j = 0; j < 3; j++)
      b.v[j] = v[j] & ~b.v[j];
    return b;
  }
};
unsigned cuts[160], goal, look[20][256];
bool ok(const Set &x) {
  unsigned a = 0;
  for (int i = 0; i < 20; i++) {
    a |= look[i][((x.v[i / 8] >> (8 * (i % 8))) & 255)];
    if (a == goal)
      return true;
  }
  return false;
}
struct Term {
  U mask = 0;
  unsigned y[160]{};
  Set bits[36]{};
};
#include <cstdlib>
#include <map>
#include <unordered_map>
#include <unordered_set>
int main(int argc, char **argv) {
  assert(argc == 2);
  int degree = atoi(argv[1]);
  assert(degree == 0 || (degree >= 4 && degree <= 36));
  int n, m, k;
  cin >> n >> m >> k;
  assert(n <= 160 && k < 32);
  goal = (1u << k) - 1;
  Set all;
  for (int e = 0; e < n; e++) {
    cin >> cuts[e];
    all.set(e);
  }
  for (int i = 0; i < 20; i++)
    for (int j = 1; j < 256; j++)
      look[i][j] =
          look[i][j & (j - 1)] | cuts[8 * i + countr_zero(unsigned(j))];
  vector<Term> single, pairs(1);
  for (int i = 0; i < m; i++) {
    Term t;
    cin >> t.mask;
    for (int e = 0; e < n; e++)
      cin >> t.y[e];
    (popcount(t.mask) == 1 ? single : pairs).push_back(t);
  }

  int edges;
  cin >> edges;
  vector<vector<int>> bank(edges);
  int top = 0;
  for (auto &b : bank) {
    int i;
    while (cin >> i && i >= 0) {
      b.push_back(i);
      top = max(i, top);
    }
  }
  assert(edges <= 192);
  vector<U> atoms(top + 1);
  for (auto &x : atoms)
    cin >> x;
  using Graph = array<U, 6>;
  map<Graph, int> index;
  struct Row {
    U mask;
    int graph;
  };
  struct Group {
    U a, b;
    vector<Row> entries;
  };
  vector<Group> groups;
  assert(single.size() == 36);
  auto wt = [&](auto &a) {
    int count = 0;
    for (int j = 0; j < n; j++)
      count += a.y[j] != 0;
    return count;
  };
  stable_sort(single.begin(), single.end(),
              [&](auto &a, auto &b) { return wt(a) > wt(b); });
  Term ones;
  Set forced[36]{};
  for (int e = 0; e < n; e++) {
    unsigned piv[24]{};
    int id[24]{};
    auto add = [&](Term &t, int index) {
      unsigned x = t.y[e];
      U masks = 0;
      for (int j = 23; j >= 0; j--)
        if (x >> j & 1) {
          if (piv[j]) {
            x ^= piv[j];
            masks |= 1ULL << id[j];
          } else if (index >= 0) {
            piv[j] = x;
            id[j] = index;
            forced[index].set(e);
            masks |= 1ULL << index;
            x = 0;
            break;
          }
        }
      t.y[e] = x;
      while (masks) {
        t.bits[countr_zero(masks)].set(e);
        masks &= masks - 1;
      }
    };
    for (int i = 35; i >= 0; i--)
      add(single[i], i);
    ones.y[e] = 16777215;
    add(ones, -1);
    for (auto &t : pairs)
      add(t, -1);
  }
  unsigned long long hist[37]{};
  {
    for (int i = 0; i < (int)pairs.size(); ++i)
      for (int j = 0; j < max(i, 1); ++j) {
        auto &a = pairs[i];
        auto &b = pairs[j];
        U used = a.mask | b.mask;
        Set A{}, B{}, rhs[36]{};
        for (int e = 0; e < n; e++) {
          unsigned w = a.y[e] ^ b.y[e];
          if (!w)
            A.set(e);
          if (w == ones.y[e])
            B.set(e);
        }
        if (!ok(A) || !ok(B))
          continue;
        groups.push_back({min(a.mask, b.mask), max(a.mask, b.mask), {}});
        vector<unsigned> base;
        for (auto x : atoms)
          base.push_back((a.mask && (x & a.mask) == a.mask) ^
                         (b.mask && (x & b.mask) == b.mask));

        for (int t = 0; t < 36; t++)
          rhs[t] = a.bits[t] ^ b.bits[t];
        int free[37]{};
        for (int t = 35; t >= 0; t--)
          free[t] = free[t + 1] + !(used & single[t].mask);
        auto walk = [&](auto &&rec, int t, Set zero, Set one, U linear,
                        int remain) -> void {
          if (t == 36) {
            int d = popcount(used | linear);
            ++hist[d];

            Graph g{};
            for (int j = 0; j < edges; j++) {
              unsigned h = 0;
              for (auto x : bank[j]) {
                h |= 1u << ((popcount(linear & atoms[x]) & 1) ^ base[x]);
                if (h == 3)
                  break;
              }
              for (int l = 0; l < 2; l++)
                if (h >> l & 1)
                  g[3 * l + (j >> 6)] |= 1ULL << (j & 63);
            }
            int id = index.emplace(g, int(index.size())).first->second;
            groups.back().entries.push_back({linear, id});
            return;
          }
          auto v = rhs[t];
          if (!degree || remain <= free[t + 1]) {
            auto x = zero.minus(v), y = one.minus(v ^ ones.bits[t]);
            if (ok(x) && ok(y))
              rec(rec, t + 1, x, y, linear, remain);
          }
          int d = !(used & single[t].mask);
          if (!degree || remain >= d) {
            v = v ^ forced[t];
            auto x = zero.minus(v), y = one.minus(v ^ ones.bits[t]);
            if (ok(x) && ok(y)) {
              for (int r = t + 1; r < 36; r++)
                rhs[r] = rhs[r] ^ single[t].bits[r];
              rec(rec, t + 1, x, y, linear | single[t].mask, remain - d);
              for (int r = t + 1; r < 36; r++)
                rhs[r] = rhs[r] ^ single[t].bits[r];
            }
          }
        };
        walk(walk, 0, A, B, 0, degree - popcount(used));
      }
  }
  vector<Graph> keys(index.size());
  for (auto &[g, i] : index)
    keys[i] = g;
  cout << keys.size() << "\n";
  for (auto &g : keys) {
    for (auto x : g)
      cout << x << " ";
    cout << "\n";
  }
  cout.flush();
  vector<int> ok(keys.size());
  for (int &x : ok)
    cin >> x;
  U wins[37]{}, gap[37]{}, disconnected[37]{}, lo[37]{}, hi[37]{};
  fill(lo, lo + 37, 100);
  array<U, 4> first = {99, 0, 0, 0};
  vector<vector<U>> large;
  for (auto &[a, b, R] : groups) {
    sort(R.begin(), R.end(),
         [](auto p, auto q) { return popcount(p.mask) < popcount(q.mask); });
    unordered_map<U, bool> reachable;
    U core = a | b;
    vector<U> roots;
    for (auto [m, id] : R)
      if (ok[id]) {
        int d = popcount(m | core);
        ++wins[d];
        bool possible = d == 6;
        if (d == 6)
          roots.push_back(m);
        U parents = 0;
        for (U t = m & ~core; t; t &= t - 1) {
          auto it = reachable.find(m ^ (t & -t));
          if (it != reachable.end()) {
            parents++;
            possible |= it->second;
          }
        }
        lo[d] = min(lo[d], parents);
        hi[d] = max(hi[d], parents);
        if (!parents && d > 6) {
          ++gap[d];
          first = min(first, {U(d), m, a, b});
        }
        if (!possible)
          ++disconnected[d];
        reachable[m] = possible;
        if (d == 24) {
          vector<U> row = {m, a, b};
          for (U r : roots)
            if (!(r & ~m) && !((m ^ r) & core)) {
              unordered_set<U> seen;
              auto visit = [&](auto &&rec, U x) -> bool {
                if (x == r)
                  return true;
                if (!seen.insert(x).second)
                  return false;
                for (U t = x ^ r; t; t &= t - 1) {
                  U v = x ^ (t & -t);
                  if (reachable.count(v) && rec(rec, v))
                    return true;
                }
                return false;
              };
              if (visit(visit, m))
                row.push_back(r);
            }
          large.push_back(row);
        }
      }
  }
  for (int d = 0; d <= 36; d++)
    cout << hist[d] << " " << wins[d] << " " << gap[d] << " " << disconnected[d]
         << " " << lo[d] << " " << hi[d] << "\n";
  for (auto x : first)
    cout << x << " ";
  cout << "\n";
  for (auto &r : large) {
    for (auto x : r)
      cout << x << " ";
    cout << "\n";
  }
}
