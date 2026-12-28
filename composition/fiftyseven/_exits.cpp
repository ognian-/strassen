#include "_exterior.hpp"
using namespace exterior;
int main() {
  read();
  Network g;
  struct Counter {
    int places = 0, mincalls = 99, maxcalls = 0, steps = 0, vertex = -1;
  };
  vector<int> depth{0, 1};
  map<tuple<int, int, int, int>, Counter> departures;
  map<tuple<int, int, int>, int> found;
  auto filter = [](const State &, const State &, Move, int r) {
    return r <= OLD;
  };
  auto record = [&](int j, const State &s, State &t, Move z, Tag id, int v) {
    int d = outside(id);
    if (!d)
      return;
    assert((v != 0) == (d == 1));
    int a = z.n == 2 ? 1 : -1;
    found[{s.k, d, a}]++;
    auto &u = departures[{id.a, id.b, id.u, a}];
    u.mincalls = min(u.mincalls, s.k);
    u.maxcalls = max(u.maxcalls, s.k);
    ++u.places;
    if (u.vertex == -1)
      u.vertex = j;
    State q = t;
    q.step();
    if (q.k > s.k)
      ++u.steps;
  };
  bool done = g.construct(filter, record);
  assert(done && g.positions() == 33868 && g.arcs == 134515);
  for (int j = 0; j < g.positions(); ++j)
    for (auto e : g.out[j])
      if (e.v == int(depth.size()))
        depth.push_back(depth[j] + 1);
  assert(int(depth.size()) == g.positions());
  printf("base %d %d %d\n", g.positions(), g.arcs, depth[g.ids.at(goal)]);
  for (auto &[key, v] : found) {
    auto [a, b, c] = key;
    printf("level %d %d %d %d\n", a, b, c, v);
  }
  for (auto &[key, u] : departures) {
    auto [a, b, c, t] = key;
    printf("exit %d %d %d %d %d %d %d %d %d %d\n", a, b, c, t, u.places,
           u.mincalls, u.maxcalls, u.steps, u.vertex, depth[u.vertex] + 1);
  }
}
