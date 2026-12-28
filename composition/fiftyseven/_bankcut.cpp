// Excluding short balanced paths by two exact additive projections.
// A nonempty intersection must be checked with every original balance.
#include "_bank.hpp"
#include <cstdint>
#include <sstream>
using namespace ledger;

using R = uint64_t;
struct Record {
  R r;
  int x, cost, parent, edge, next, length;
};
static R residue[N + 1];
static int budget, depth;
static size_t stop;
struct Layer {
  const Tape &g;
  deque<Record> data;
  vector<int> buckets;
  bool rev;
  int limit;
  Layer(const Tape &source, bool side, int d)
      : g(source), buckets(1 << 20, -1), rev(side), limit(d) {}
  int locate(R r, int x, int cost) const {
    R u = (r + (R(x) << 32) + R(cost)) * 0x9e3779b97f4a7c15ull;
    int i = int((u ^ (u >> 32)) & (buckets.size() - 1));
    for (int j = buckets[i]; j >= 0; j = data[j].next) {
      const auto &h = data[j];
      if (h.x == x && h.r == r && h.cost - h.length * unit == cost)
        return j;
    }
    return ~i;
  }
  bool put(const Record &a) {
    int i = locate(a.r, a.x, a.cost - a.length * unit);
    if (i >= 0) {
      assert(data[i].length <= a.length);
      return false;
    }
    int j = ~i;
    data.push_back(a);
    data.back().next = buckets[j];
    buckets[j] = int(data.size()) - 1;
    return true;
  }
  bool traverse() {
    int root = rev ? g.finish : g.start;
    put(Record{0, root, 0, -1, -1, -1, 0});
    const auto &d = g.distances[!rev];
    for (int i = 0; i < int(data.size()); ++i) {
      const auto &a = data[i];
      if (a.length >= limit)
        break;
      for (int k : g.edges[rev][a.x]) {
        auto e = g.E[k];
        int x = rev ? e.a : e.b;
        int cost = a.cost + e.w();
        if (cost + d[x] > budget)
          continue;
        int j = rev ? -e.t : e.t;
        R r = a.r + (j > 0 ? residue[j] : -residue[-j]);
        // cost minus length times unit is also an additive ledger.
        put(Record{r, x, cost, i, k, -1, a.length + 1});
        if (data.size() > stop)
          return false;
      }
    }
    return true;
  }
  vector<int> path(int i) const {
    vector<int> v;
    for (; data[i].edge >= 0; i = data[i].parent)
      v.push_back(g.E[data[i].edge].t);
    if (!rev)
      reverse(v.begin(), v.end());
    return v;
  }
};
static void test(Tape &g, int half) {
  Layer A(g, false, half), B(g, true, 2 * depth - half);
  bool ok = A.traverse() && B.traverse();
  cout << "visited " << A.data.size() << " " << B.data.size() << " " << int(ok)
       << "\n";
  if (!ok)
    return;
  int offers = 0;
  int least = 2 * depth + 1;
  vector<int> winner;
  for (int i = 0; i < int(B.data.size()); ++i) {
    const auto &a = B.data[i];
    // The two excess prices have opposite signs.
    {
      int j = A.locate(a.r, a.x, a.length * unit - a.cost);
      if (j < 0)
        continue;
      int l = A.data[j].length + a.length;
      ++offers;
      if (l >= least)
        continue;
      auto q = A.path(j), h = B.path(i);
      q.insert(q.end(), h.begin(), h.end());
      int charge[N + 1] = {};
      for (int t : q)
        charge[abs(t)] += (t > 0 ? 1 : -1);
      if (all_of(charge, charge + N + 1, [](int t) { return t == 0; })) {
        least = l;
        winner = q;
      }
    }
  }
  cout << "paired " << offers << " " << winner.size();
  for (int t : winner)
    cout << " " << t;
  cout << "\n";
}

int main(int argc, char **argv) {
  int half = atoi(argv[1]);
  stop = atoll(argv[2]);
  int scale;
  cin >> depth >> scale;
  assert(depth >= 1 && depth < 100 && scale > 0);
  tariff(scale);
  int prices[2 * N + 1];
  copy(z, z + 2 * N + 1, prices);
  for (int j = 1; j <= N; ++j) {
    R x = j * R(0x9e3779b97f4a7c15ull);
    for (int k = 0; k < 4; ++k)
      x = (x ^ (x >> 31)) * R(0xbf58476d1ce4e5b9ull);
    residue[j] = x;
  }
  for (int i = 3; i < argc; ++i) {
    Tape g;
    g.load(argv[i]);
    g.build();
    cout << "test " << g.id << "\n";
    unit = 1;
    fill(z, z + 2 * N + 1, 0);
    if (!g.cut(2 * depth, 2 * depth, false))
      continue;
    copy(prices, prices + 2 * N + 1, z);
    unit = scale;
    budget = 2 * unit * depth;
    if (g.cut(budget, 2 * depth, false))
      test(g, half);
    cout << flush;
  }
}
